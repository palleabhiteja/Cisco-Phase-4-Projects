"""Isolated tests for device business rules."""

import pytest

from app.models import DeviceCreate, DeviceStatus
from app.repositories.device_repository import InMemoryDeviceRepository
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)


@pytest.fixture
def service() -> DeviceService:
    return DeviceService(InMemoryDeviceRepository())


def make_device(device_id: str = "RTR-101", status: DeviceStatus = DeviceStatus.ONLINE) -> DeviceCreate:
    return DeviceCreate(
        device_id=device_id,
        name="Branch Router",
        device_type="router",
        ip_address="192.168.10.1",
        status=status,
    )


def test_register_device(service: DeviceService) -> None:
    registered = service.register(make_device())
    assert registered.device_id == "RTR-101"
    assert registered.status == DeviceStatus.ONLINE
    assert service.get("RTR-101") == registered


def test_duplicate_device_id_raises(service: DeviceService) -> None:
    service.register(make_device())
    with pytest.raises(DeviceAlreadyExistsError):
        service.register(make_device())


def test_missing_device_raises(service: DeviceService) -> None:
    with pytest.raises(DeviceNotFoundError):
        service.get("MISSING")
    with pytest.raises(DeviceNotFoundError):
        service.update_status("MISSING", DeviceStatus.OFFLINE)


def test_initial_offline_registration_does_not_alert(service: DeviceService) -> None:
    service.register(make_device(status=DeviceStatus.OFFLINE))
    assert service.list_alerts() == []


def test_online_to_offline_creates_one_alert(service: DeviceService) -> None:
    service.register(make_device())
    service.update_status("RTR-101", DeviceStatus.OFFLINE)
    alerts = service.list_alerts()
    assert len(alerts) == 1
    assert alerts[0].device_id == "RTR-101"
    assert "offline" in alerts[0].message
    assert alerts[0].timestamp.tzinfo is not None


def test_repeated_offline_update_does_not_add_alert(service: DeviceService) -> None:
    service.register(make_device())
    service.update_status("RTR-101", DeviceStatus.OFFLINE)
    service.update_status("RTR-101", DeviceStatus.OFFLINE)
    assert len(service.list_alerts()) == 1
