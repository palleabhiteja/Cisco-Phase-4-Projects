"""In-memory storage for devices and alerts."""

from typing import Optional

from app.models import AlertResponse, DeviceCreate, DeviceResponse, DeviceStatus


class InMemoryDeviceRepository:
    """Store data for the lifetime of this repository instance."""

    def __init__(self) -> None:
        self._devices: dict[str, DeviceResponse] = {}
        self._alerts: list[AlertResponse] = []

    def add_device(self, device: DeviceCreate) -> DeviceResponse:
        stored = DeviceResponse(**device.model_dump())
        self._devices[stored.device_id] = stored
        return stored.model_copy(deep=True)

    def list_devices(self) -> list[DeviceResponse]:
        return [device.model_copy(deep=True) for device in self._devices.values()]

    def get_device(self, device_id: str) -> Optional[DeviceResponse]:
        device = self._devices.get(device_id)
        return device.model_copy(deep=True) if device else None

    def update_status(self, device_id: str, status: DeviceStatus) -> Optional[DeviceResponse]:
        device = self._devices.get(device_id)
        if device is None:
            return None
        updated = device.model_copy(update={"status": status}, deep=True)
        self._devices[device_id] = updated
        return updated.model_copy(deep=True)

    def save_alert(self, alert: AlertResponse) -> AlertResponse:
        stored = alert.model_copy(deep=True)
        self._alerts.append(stored)
        return stored.model_copy(deep=True)

    def list_alerts(self) -> list[AlertResponse]:
        return [alert.model_copy(deep=True) for alert in self._alerts]
