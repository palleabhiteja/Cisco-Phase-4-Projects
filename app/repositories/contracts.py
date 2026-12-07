"""Repository contracts (Protocols) for NetPulse."""

from __future__ import annotations
from typing import Protocol, List
from app.models.device import Device, Alert


class DeviceRepository(Protocol):
    """Contract for device storage and retrieval."""
    
    def create_device(self, device: Device) -> Device:
        """Create a new device. Raises DeviceAlreadyExistsError if it exists."""
        ...
    
    def get_device(self, device_id: str) -> Device:
        """Get a device by ID. Raises DeviceNotFoundError if not found."""
        ...
    
    def list_devices(self) -> List[Device]:
        """List all devices."""
        ...
    
    def update_device_status(self, device_id: str, status: str) -> Device:
        """Update device status. Raises DeviceNotFoundError if not found."""
        ...
    
    def add_alert(self, alert: Alert) -> Alert:
        """Add an alert to storage."""
        ...
    
    def list_alerts(self) -> List[Alert]:
        """List all alerts."""
        ...
    
    def alert_exists_for_transition(self, device_id: str, from_status: str, to_status: str) -> bool:
        """Check if an alert already exists for this device transition."""
        ...
