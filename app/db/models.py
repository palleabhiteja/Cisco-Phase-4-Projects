"""SQLAlchemy ORM models for NetPulse."""

from __future__ import annotations
from sqlalchemy import Column, String, DateTime
from sqlalchemy.sql import func
from app.db.database import Base


class DeviceRow(Base):
    """ORM model for devices table."""
    
    __tablename__ = "devices"
    
    device_id = Column(String, primary_key=True)
    name = Column(String, nullable=False)
    device_type = Column(String, nullable=False)
    ip_address = Column(String, nullable=False)
    status = Column(String, nullable=False)


class AlertRow(Base):
    """ORM model for alerts table."""
    
    __tablename__ = "alerts"
    
    alert_id = Column(String, primary_key=True)
    device_id = Column(String, nullable=False)
    message = Column(String, nullable=False)
    alert_type = Column(String, nullable=False)
    timestamp = Column(DateTime, server_default=func.now(), nullable=False)
