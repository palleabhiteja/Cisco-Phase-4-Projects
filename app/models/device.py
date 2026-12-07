"""Device domain models for NetPulse."""

from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Literal, List
from datetime import datetime


class Device(BaseModel):
    """Device domain object."""
    device_id: str
    name: str
    device_type: str
    ip_address: str
    status: Literal["online", "offline"]


class DeviceCreate(BaseModel):
    """Request model for creating a device."""
    device_id: str
    name: str
    device_type: str
    ip_address: str
    status: Literal["online", "offline"] = "online"


class DeviceStatusUpdate(BaseModel):
    """Request model for updating device status."""
    status: Literal["online", "offline"]


class DeviceSummary(BaseModel):
    """Summary of devices in the system."""
    total_devices: int
    online_count: int
    offline_count: int
    device_types: List[str]


class Alert(BaseModel):
    """Alert domain object."""
    alert_id: str
    device_id: str
    message: str
    alert_type: str
    created_at: datetime = Field(default_factory=datetime.utcnow)


class ProbeResult(BaseModel):
    """Result from simulated device probe."""
    device_id: str
    reachable: bool
    simulated: bool
