import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import Base, Device, app, get_session
from scripts.seed_devices import DEVICES, seed


@pytest.fixture
def database():
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    Base.metadata.create_all(engine)
    factory = sessionmaker(bind=engine, expire_on_commit=False)
    yield factory
    engine.dispose()


@pytest.fixture
def client(database):
    def override_session():
        with database() as session:
            yield session

    app.dependency_overrides[get_session] = override_session
    test_client = TestClient(app)
    yield test_client
    test_client.close()
    app.dependency_overrides.clear()


def test_seed_is_idempotent_and_preserves_existing(database):
    with database() as session:
        original = Device(name="Original", device_type="router", ip_address="10.0.0.1", status="online")
        session.add(original)
        session.commit()
        assert seed(session) == (15, 0)
        assert seed(session) == (0, 15)
        records = session.scalars(select(Device)).all()
        assert len(records) == 16
        assert session.get(Device, original.device_id).name == "Original"
        assert {(item.name, item.device_type, item.ip_address, item.status) for item in records if item.name != "Original"} == set(DEVICES)


def test_seed_skips_ip_conflict_without_overwriting(database):
    with database() as session:
        session.add(Device(name="Existing", device_type="server", ip_address=DEVICES[0][2], status="offline"))
        session.commit()
        assert seed(session) == (14, 1)
        assert session.scalar(select(Device).where(Device.name == "Existing")).status == "offline"


def test_list_filters_and_pagination(client, database):
    with database() as session:
        seed(session)
    all_devices = client.get("/devices").json()
    assert len(all_devices) == 15
    assert [device["device_id"] for device in all_devices] == sorted(device["device_id"] for device in all_devices)
    assert len(client.get("/devices", params={"status": "offline"}).json()) == 4
    assert len(client.get("/devices", params={"device_type": "router"}).json()) == 5
    assert len(client.get("/devices", params={"search": "Cisco"}).json()) == 2
    assert client.get("/devices", params={"limit": 5, "offset": 5}).json() == all_devices[5:10]
    assert client.get("/devices", params={"offset": 5}).json() == all_devices[5:]


@pytest.mark.parametrize("params", [{"limit": 0}, {"limit": 101}, {"offset": -1}])
def test_invalid_pagination(client, params):
    assert client.get("/devices", params=params).status_code == 422


def test_create_update_and_request_id(client):
    response = client.post("/devices", json={"name": "Test", "device_type": "router", "ip_address": "10.0.0.1"}, headers={"X-Request-ID": "test-request"})
    assert response.status_code == 201
    assert response.headers["X-Request-ID"] == "test-request"
    device = response.json()
    assert device["status"] == "offline"
    updated = client.patch(f"/devices/{device['device_id']}/status", json={"status": "online"})
    assert updated.json()["status"] == "online"
    assert client.post("/devices", json={"name": "Test", "device_type": "router", "ip_address": "10.0.0.2"}).status_code == 409