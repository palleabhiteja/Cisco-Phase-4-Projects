"""FastAPI application for NetPulse."""

from __future__ import annotations
from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import JSONResponse
from typing import List
from sqlalchemy.orm import Session
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device import DeviceService
from app.services.probe import simulate_device_probe
from app.models.device import DeviceCreate, DeviceStatusUpdate, Device, Alert, DeviceSummary, ProbeResult
from app.exceptions import DeviceAlreadyExistsError, DeviceNotFoundError
from app.db.database import engine, Base, get_session
from app.db import models  # noqa: F401 - Import to register ORM models


# Create all tables at startup
Base.metadata.create_all(bind=engine)

# Create FastAPI app
app = FastAPI(
    title="NetPulse",
    description="Network device monitoring system",
    version="2.0.0"
)


def get_device_service(session: Session = Depends(get_session)) -> DeviceService:
    """Dependency to provide DeviceService with SQLAlchemy repository."""
    repository = SQLAlchemyDeviceRepository(session)
    return DeviceService(repository)


# Exception handlers for domain errors
@app.exception_handler(DeviceAlreadyExistsError)
async def handle_device_already_exists(request, exc: DeviceAlreadyExistsError):
    """Handle DeviceAlreadyExistsError with 409 Conflict."""
    return JSONResponse(
        status_code=409,
        content={"detail": str(exc)}
    )


@app.exception_handler(DeviceNotFoundError)
async def handle_device_not_found(request, exc: DeviceNotFoundError):
    """Handle DeviceNotFoundError with 404 Not Found."""
    return JSONResponse(
        status_code=404,
        content={"detail": str(exc)}
    )


# Health check endpoint
@app.get("/health")
def health():
    """Health check endpoint."""
    return {"status": "ok"}


# Device endpoints
@app.post("/devices", response_model=Device, status_code=201)
def create_device(device_create: DeviceCreate, service: DeviceService = Depends(get_device_service)):
    """
    Register a new device.
    
    Raises:
        409 Conflict: If device already exists.
    """
    return service.create_device(device_create)


@app.get("/devices", response_model=List[Device])
def list_devices(service: DeviceService = Depends(get_device_service)):
    """List all registered devices."""
    return service.list_devices()


@app.get("/devices/summary", response_model=DeviceSummary)
def get_devices_summary(service: DeviceService = Depends(get_device_service)):
    """
    Get a summary of all devices including counts and unique types.
    
    Note: This route must be declared before /devices/{device_id} to avoid routing conflicts.
    """
    return service.get_device_summary()


@app.get("/devices/{device_id}", response_model=Device)
def get_device(device_id: str, service: DeviceService = Depends(get_device_service)):
    """
    Get a device by ID.
    
    Raises:
        404 Not Found: If device does not exist.
    """
    return service.get_device(device_id)


@app.patch("/devices/{device_id}/status", response_model=Device)
def update_device_status(device_id: str, status_update: DeviceStatusUpdate, service: DeviceService = Depends(get_device_service)):
    """
    Update device status.
    
    Raises:
        404 Not Found: If device does not exist.
        
    Returns:
        Updated device. If status changes from online to offline and no prior alert exists,
        an alert is created and returned in the response.
    """
    updated_device, alert = service.update_device_status(
        device_id, 
        status_update.status
    )
    return updated_device


@app.get("/alerts", response_model=List[Alert])
def list_alerts(service: DeviceService = Depends(get_device_service)):
    """List all alerts."""
    return service.list_alerts()


@app.get("/devices/{device_id}/probe", response_model=ProbeResult)
async def probe_device(device_id: str, service: DeviceService = Depends(get_device_service)):
    """
    Simulate an asynchronous device probe.
    
    This is a simulation only: does not change device status or generate alerts.
    
    Raises:
        404 Not Found: If device does not exist.
        
    Returns:
        ProbeResult with simulated reachability data.
    """
    # Verify device exists
    service.get_device(device_id)
    # Perform simulated probe
    return await simulate_device_probe(device_id)

