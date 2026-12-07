"""In-memory repository implementation for NetPulse."""

from __future__ import annotations
from app.models.device import Device, Alert
from app.exceptions import DeviceAlreadyExistsError, DeviceNotFoundError
from app.repositories.contracts import DeviceRepository
from uuid import uuid4
from typing import Dict, List


class InMemoryDeviceRepository:
    """In-memory implementation of DeviceRepository Protocol."""
    
    def __init__(self):
        """Initialize the repository with empty storage."""
        self._devices: Dict[str, Device] = {}
        self._alerts: Dict[str, Alert] = {}
    
    def create_device(self, device: Device) -> Device:
        """Create a new device. Raises DeviceAlreadyExistsError if it exists."""
        if device.device_id in self._devices:
            raise DeviceAlreadyExistsError(device.device_id)
        self._devices[device.device_id] = device
        return device
    
    def get_device(self, device_id: str) -> Device:
        """Get a device by ID. Raises DeviceNotFoundError if not found."""
        if device_id not in self._devices:
            raise DeviceNotFoundError(device_id)
        return self._devices[device_id]
    
    def list_devices(self) -> List[Device]:
        """List all devices."""
        return list(self._devices.values())
    
    def update_device_status(self, device_id: str, status: str) -> Device:
        """Update device status. Raises DeviceNotFoundError if not found."""
        if device_id not in self._devices:
            raise DeviceNotFoundError(device_id)
        device = self._devices[device_id]
        device.status = status
        self._devices[device_id] = device
        return device
    
    def add_alert(self, alert: Alert) -> Alert:
        """Add an alert to storage."""
        self._alerts[alert.alert_id] = alert
        return alert
    
    def list_alerts(self) -> List[Alert]:
        """List all alerts."""
        return list(self._alerts.values())
    
    def alert_exists_for_transition(self, device_id: str, from_status: str, to_status: str) -> bool:
        """Check if an alert already exists for this device transition.
        
        Only returns True if the most recent alert for this device matches this exact transition.
        """
        # Find the most recent alert for this device
        most_recent = None
        for alert in self._alerts.values():
            if alert.device_id == device_id:
                if most_recent is None or alert.created_at > most_recent.created_at:
                    most_recent = alert
        
        if most_recent is None:
            return False
        
        # Check if this alert matches the transition
        return f"changed from {from_status} to {to_status}" in most_recent.message
        return False
