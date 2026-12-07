"""Device service for NetPulse business logic."""

from __future__ import annotations
from uuid import uuid4
from typing import List, Tuple, Optional
from app.models.device import Device, DeviceCreate, Alert, DeviceSummary
from app.exceptions import DeviceAlreadyExistsError, DeviceNotFoundError
from app.repositories.contracts import DeviceRepository


class DeviceService:
    """Service for device operations and business rules."""
    
    def __init__(self, repository: DeviceRepository):
        """Initialize service with a repository implementation."""
        self.repository = repository
    
    def create_device(self, device_create: DeviceCreate) -> Device:
        """
        Create a new device.
        
        Raises:
            DeviceAlreadyExistsError: If device already exists.
        """
        device = Device(**device_create.model_dump())
        return self.repository.create_device(device)
    
    def get_device(self, device_id: str) -> Device:
        """
        Get a device by ID.
        
        Raises:
            DeviceNotFoundError: If device not found.
        """
        return self.repository.get_device(device_id)
    
    def list_devices(self) -> List[Device]:
        """List all devices."""
        return self.repository.list_devices()
    
    def update_device_status(self, device_id: str, status: str) -> Tuple[Device, Optional[Alert]]:
        """
        Update device status and generate alert if status changed from online to offline.
        
        Returns:
            Tuple of (updated_device, alert_or_none)
            
        Raises:
            DeviceNotFoundError: If device not found.
        """
        device = self.repository.get_device(device_id)
        old_status = device.status
        updated_device = self.repository.update_device_status(device_id, status)
        
        alert = None
        if old_status == "online" and status == "offline":
            # Check if alert already exists for this transition
            if not self.repository.alert_exists_for_transition(device_id, old_status, status):
                alert_obj = Alert(
                    alert_id=str(uuid4()),
                    device_id=device_id,
                    message=f"Device {device_id} changed from {old_status} to {status}",
                    alert_type="status_change"
                )
                alert = self.repository.add_alert(alert_obj)
        
        return updated_device, alert
    
    def list_alerts(self) -> List[Alert]:
        """List all alerts."""
        return self.repository.list_alerts()
    
    def get_device_summary(self) -> DeviceSummary:
        """
        Get a summary of all devices using Python collections.
        
        Returns:
            DeviceSummary with counts and unique sorted device types.
        """
        devices = self.repository.list_devices()
        
        total_devices = len(devices)
        online_count = sum(1 for d in devices if d.status == "online")
        offline_count = sum(1 for d in devices if d.status == "offline")
        
        # Use a set for unique device types, then sort
        device_types_set = {d.device_type for d in devices}
        device_types = sorted(list(device_types_set))
        
        return DeviceSummary(
            total_devices=total_devices,
            online_count=online_count,
            offline_count=offline_count,
            device_types=device_types
        )
