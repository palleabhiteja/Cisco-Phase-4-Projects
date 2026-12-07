from fastapi.testclient import TestClient

from app.main import app, get_connection, init_db


client = TestClient(app)


def setup_function():
    init_db()
    with get_connection() as connection:
        connection.execute("DELETE FROM devices WHERE device_id = 'RTR-900'")


def test_seed_devices_load():
    response = client.get("/devices")
    assert response.status_code == 200
    assert len(response.json()) >= 16


def test_search_by_name():
    response = client.get("/devices", params={"search": "Chennai"})
    assert response.status_code == 200
    assert len(response.json()) == 3


def test_status_filter():
    response = client.get("/devices", params={"status": "offline"})
    assert response.status_code == 200
    assert all(device["status"] == "offline" for device in response.json())


def test_device_type_filter():
    response = client.get("/devices", params={"device_type": "router"})
    assert response.status_code == 200
    assert all(device["device_type"] == "router" for device in response.json())


def test_combined_filters():
    response = client.get("/devices", params={"status": "online", "device_type": "router"})
    assert response.status_code == 200
    assert all(device["status"] == "online" and device["device_type"] == "router" for device in response.json())


def test_empty_search():
    response = client.get("/devices", params={"search": "NoSuchDevice"})
    assert response.status_code == 200
    assert response.json() == []


def test_create_and_duplicate_device():
    payload = {
        "device_id": "RTR-900",
        "name": "Test Edge Router",
        "device_type": "router",
        "ip_address": "192.168.200.1",
        "status": "online",
        "location": "Test Lab",
    }
    created = client.post("/devices", json=payload)
    assert created.status_code == 201
    assert created.json()["device_id"] == "RTR-900"

    duplicate = client.post("/devices", json=payload)
    assert duplicate.status_code == 409
    assert "already exists" in duplicate.json()["detail"]


def test_invalid_ip():
    response = client.post("/devices", json={
        "device_id": "RTR-901",
        "name": "Invalid Router",
        "device_type": "router",
        "ip_address": "not-an-ip",
    })
    assert response.status_code == 422


def test_request_id_header():
    response = client.get("/devices", headers={"X-Request-ID": "test-request"})
    assert response.headers["X-Request-ID"] == "test-request"
