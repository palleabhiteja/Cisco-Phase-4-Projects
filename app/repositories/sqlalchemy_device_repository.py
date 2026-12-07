"""SQLAlchemy repository implementation for NetPulse."""

from __future__ import annotations
from typing import List
from sqlalchemy import select
from sqlalchemy.orm import Session
from app.models.device import Device, Alert
from app.exceptions import DeviceAlreadyExistsError, DeviceNotFoundError
from app.repositories.contracts import DeviceRepository
from app.db.models import DeviceRow, AlertRow


class SQLAlchemyDeviceRepository:
    """SQLAlchemy implementation of DeviceRepository Protocol."""
    
    def __init__(self, session: Session):
        """Initialize repository with a SQLAlchemy session."""
        self.session = session
    
    def create_device(self, device: Device) -> Device:
        """Create a new device. Raises DeviceAlreadyExistsError if it exists."""
        # Check if device already exists
        existing = self.session.execute(
            select(DeviceRow).where(DeviceRow.device_id == device.device_id)
        ).scalar_one_or_none()
        
        if existing is not None:
            raise DeviceAlreadyExistsError(device.device_id)
        
        # Create new device row
        device_row = DeviceRow(
            device_id=device.device_id,
            name=device.name,
            device_type=device.device_type,
            ip_address=device.ip_address,
            status=device.status
        )
        self.session.add(device_row)
        self.session.flush()
        
        # Return as domain object
        return self._row_to_device(device_row)
    
    def get_device(self, device_id: str) -> Device:
        """Get a device by ID. Raises DeviceNotFoundError if not found."""
        device_row = self.session.execute(
            select(DeviceRow).where(DeviceRow.device_id == device_id)
        ).scalar_one_or_none()
        
        if device_row is None:
            raise DeviceNotFoundError(device_id)
        
        return self._row_to_device(device_row)
    
    def list_devices(self) -> List[Device]:
        """List all devices."""
        device_rows = self.session.execute(select(DeviceRow)).scalars().all()
        return [self._row_to_device(row) for row in device_rows]
    
    def update_device_status(self, device_id: str, status: str) -> Device:
        """Update device status. Raises DeviceNotFoundError if not found."""
        device_row = self.session.execute(
            select(DeviceRow).where(DeviceRow.device_id == device_id)
        ).scalar_one_or_none()
        
        if device_row is None:
            raise DeviceNotFoundError(device_id)
        
        device_row.status = status
        self.session.flush()
        
        return self._row_to_device(device_row)
    
    def add_alert(self, alert: Alert) -> Alert:
        """Add an alert to storage."""
        alert_row = AlertRow(
            alert_id=alert.alert_id,
            device_id=alert.device_id,
            message=alert.message,
            alert_type=alert.alert_type,
            timestamp=alert.created_at
        )
        self.session.add(alert_row)
        self.session.flush()
        
        return self._row_to_alert(alert_row)
    
    def list_alerts(self) -> List[Alert]:
        """List all alerts."""
        alert_rows = self.session.execute(select(AlertRow)).scalars().all()
        return [self._row_to_alert(row) for row in alert_rows]
    
    def alert_exists_for_transition(self, device_id: str, from_status: str, to_status: str) -> bool:
        """Check if an alert already exists for this device transition."""
        # Find the most recent alert for this device
        alert_rows = self.session.execute(
            select(AlertRow).where(AlertRow.device_id == device_id).order_by(AlertRow.timestamp.desc())
        ).scalars().all()
        
        if not alert_rows:
            return False
        
        most_recent = alert_rows[0]
        
        # Check if this alert matches the transition
        return f"changed from {from_status} to {to_status}" in most_recent.message
    
    @staticmethod
    def _row_to_device(row: DeviceRow) -> Device:
        """Convert a DeviceRow ORM object to a Device domain object."""
        return Device(
            device_id=row.device_id,
            name=row.name,
            device_type=row.device_type,
            ip_address=row.ip_address,
            status=row.status
        )
    
    @staticmethod
    def _row_to_alert(row: AlertRow) -> Alert:
        """Convert an AlertRow ORM object to an Alert domain object."""
        return Alert(
            alert_id=row.alert_id,
            device_id=row.device_id,
            message=row.message,
            alert_type=row.alert_type,
            created_at=row.timestamp
        )
