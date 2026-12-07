"""Device and alert API endpoints."""

from fastapi import APIRouter, HTTPException, status

from app.models import AlertResponse, DeviceCreate, DeviceResponse, DeviceStatus, StatusUpdate
from app.services.device_service import (
    DeviceAlreadyExistsError,
    DeviceNotFoundError,
    DeviceService,
)

router = APIRouter()


def get_service() -> DeviceService:
    """Return the application-wide service instance (set by app.main)."""
    from app.main import device_service

    return device_service


@router.post(
    "/devices",
    response_model=DeviceResponse,
    status_code=status.HTTP_201_CREATED,
    responses={409: {"description": "A device with this ID already exists."}},
)
def register_device(device: DeviceCreate) -> DeviceResponse:
    try:
        return get_service().register(device)
    except DeviceAlreadyExistsError as exc:
        raise HTTPException(status_code=409, detail=f"Device '{exc}' already exists") from exc


@router.get("/devices", response_model=list[DeviceResponse])
def list_devices() -> list[DeviceResponse]:
    return get_service().list_devices()


@router.get(
    "/devices/{device_id}",
    response_model=DeviceResponse,
    responses={404: {"description": "Device not found."}},
)
def get_device(device_id: str) -> DeviceResponse:
    try:
        return get_service().get(device_id)
    except DeviceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"Device '{device_id}' not found") from exc


@router.patch(
    "/devices/{device_id}/status",
    response_model=DeviceResponse,
    responses={404: {"description": "Device not found."}},
)
def update_device_status(device_id: str, update: StatusUpdate) -> DeviceResponse:
    try:
        return get_service().update_status(device_id, DeviceStatus(update.status))
    except DeviceNotFoundError as exc:
        raise HTTPException(status_code=404, detail=f"Device '{device_id}' not found") from exc


@router.get("/alerts", response_model=list[AlertResponse])
def list_alerts() -> list[AlertResponse]:
    return get_service().list_alerts()
