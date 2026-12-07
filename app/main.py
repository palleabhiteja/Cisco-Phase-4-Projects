import logging
import os
from contextlib import asynccontextmanager
from enum import Enum
from pathlib import Path
from uuid import uuid4

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from pydantic import BaseModel, ConfigDict
from sqlalchemy import String, create_engine, func, or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker

ROOT = Path(__file__).resolve().parent.parent
DATABASE_URL = os.getenv("DATABASE_URL", f"sqlite:///{ROOT / 'netpulse.db'}")
DEFAULT_PAGE_SIZE = 50
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {})
SessionLocal = sessionmaker(bind=engine, expire_on_commit=False)
logger = logging.getLogger("netpulse")


class Base(DeclarativeBase):
    pass


class DeviceStatus(str, Enum):
    online = "online"
    offline = "offline"


class Device(Base):
    __tablename__ = "devices"

    device_id: Mapped[str] = mapped_column(String, primary_key=True, default=lambda: str(uuid4()))
    name: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    device_type: Mapped[str] = mapped_column(String, nullable=False)
    ip_address: Mapped[str] = mapped_column(String, unique=True, nullable=False)
    status: Mapped[str] = mapped_column(String, nullable=False, default=DeviceStatus.offline.value)


class DeviceCreate(BaseModel):
    name: str
    device_type: str
    ip_address: str
    status: DeviceStatus = DeviceStatus.offline


class StatusUpdate(BaseModel):
    status: DeviceStatus


class DeviceResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    device_id: str
    name: str
    device_type: str
    ip_address: str
    status: DeviceStatus


def get_session():
    with SessionLocal() as session:
        yield session


@asynccontextmanager
async def lifespan(app: FastAPI):
    Base.metadata.create_all(engine)
    yield


app = FastAPI(title="NetPulse API", lifespan=lifespan)


@app.middleware("http")
async def request_logging(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID") or str(uuid4())
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    logger.info("%s %s %s request_id=%s", request.method, request.url.path, response.status_code, request_id)
    return response


@app.get("/devices", response_model=list[DeviceResponse])
def list_devices(
    status: DeviceStatus | None = None,
    device_type: str | None = None,
    search: str | None = None,
    limit: int | None = Query(default=None, ge=1, le=100),
    offset: int | None = Query(default=None, ge=0),
    session: Session = Depends(get_session),
):
    statement = select(Device)
    if status is not None:
        statement = statement.where(Device.status == status.value)
    if device_type is not None:
        statement = statement.where(func.lower(Device.device_type) == device_type.lower())
    if search:
        pattern = f"%{search}%"
        statement = statement.where(or_(Device.name.ilike(pattern), Device.ip_address.ilike(pattern)))
    statement = statement.order_by(Device.device_id)
    if offset is not None:
        statement = statement.offset(offset).limit(limit or DEFAULT_PAGE_SIZE)
    elif limit is not None:
        statement = statement.limit(limit)
    return session.scalars(statement).all()


@app.post("/devices", response_model=DeviceResponse, status_code=201)
def create_device(device: DeviceCreate, session: Session = Depends(get_session)):
    record = Device(**device.model_dump())
    session.add(record)
    try:
        session.commit()
    except IntegrityError:
        session.rollback()
        raise HTTPException(status_code=409, detail="Device name or IP address already exists")
    return record


@app.patch("/devices/{device_id}/status", response_model=DeviceResponse)
def update_status(device_id: str, update: StatusUpdate, session: Session = Depends(get_session)):
    record = session.get(Device, device_id)
    if record is None:
        raise HTTPException(status_code=404, detail="Device not found")
    record.status = update.status.value
    session.commit()
    return record