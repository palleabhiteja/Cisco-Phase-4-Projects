import json
import logging
import sqlite3
import uuid
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Literal

from fastapi import FastAPI, HTTPException, Query, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, field_validator

from app.analytics import device_analytics

DB_PATH = Path(__file__).resolve().parent.parent / "netpulse.db"
logger = logging.getLogger("netpulse")

SEED_DEVICES = [
    ("RTR-101", "Chennai-Core-Router", "router", "192.168.10.1", "online", "Chennai"),
    ("RTR-102", "Mumbai-Edge-Router", "router", "192.168.20.1", "online", "Mumbai"),
    ("RTR-103", "Delhi-Edge-Router", "router", "192.168.30.1", "offline", "Delhi"),
    ("RTR-104", "Bangalore-Core-Router", "router", "192.168.40.1", "online", "Bangalore"),
    ("SW-101", "Chennai-Access-Switch", "switch", "192.168.10.11", "online", "Chennai"),
    ("SW-102", "Mumbai-Access-Switch", "switch", "192.168.20.11", "offline", "Mumbai"),
    ("SW-103", "Delhi-Access-Switch", "switch", "192.168.30.11", "online", "Delhi"),
    ("SW-104", "Bangalore-Access-Switch", "switch", "192.168.40.11", "online", "Bangalore"),
    ("SRV-101", "Chennai-App-Server", "server", "192.168.10.21", "online", "Chennai"),
    ("SRV-102", "Mumbai-App-Server", "server", "192.168.20.21", "offline", "Mumbai"),
    ("SRV-103", "Delhi-App-Server", "server", "192.168.30.21", "online", "Delhi"),
    ("SRV-104", "Bangalore-App-Server", "server", "192.168.40.21", "online", "Bangalore"),
    ("RTR-105", "Pune-Edge-Router", "router", "192.168.50.1", "online", "Pune"),
    ("SW-105", "Pune-Access-Switch", "switch", "192.168.50.11", "offline", "Pune"),
    ("SRV-105", "Pune-App-Server", "server", "192.168.50.21", "online", "Pune"),
    ("SRV-106", "Hyderabad-Database-Server", "server", "192.168.60.21", "online", "Hyderabad"),
]


class DeviceCreate(BaseModel):
    device_id: str = Field(min_length=1, max_length=50)
    name: str = Field(min_length=1, max_length=100)
    device_type: Literal["router", "switch", "server"]
    ip_address: str = Field(min_length=7, max_length=45)
    status: Literal["online", "offline"] = "online"
    location: str | None = Field(default=None, max_length=100)

    @field_validator("device_id", "name")
    @classmethod
    def trim_required_text(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("must not be blank")
        return value

    @field_validator("device_id")
    @classmethod
    def normalize_device_id(cls, value: str) -> str:
        return value.upper()

    @field_validator("ip_address")
    @classmethod
    def validate_ip(cls, value: str) -> str:
        import ipaddress
        try:
            ipaddress.ip_address(value.strip())
        except ValueError as exc:
            raise ValueError("invalid IP address") from exc
        return value.strip()


class Device(BaseModel):
    device_id: str
    name: str
    device_type: str
    ip_address: str
    status: str
    location: str | None = None


def get_connection() -> sqlite3.Connection:
    connection = sqlite3.connect(DB_PATH)
    connection.row_factory = sqlite3.Row
    return connection


def init_db() -> None:
    with get_connection() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS devices (
                device_id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                device_type TEXT NOT NULL,
                ip_address TEXT NOT NULL,
                status TEXT NOT NULL,
                location TEXT
            )
        """)
        connection.execute("""
            CREATE TABLE IF NOT EXISTS alerts (
                id TEXT PRIMARY KEY,
                device_id TEXT NOT NULL REFERENCES devices(device_id),
                severity TEXT NOT NULL,
                message TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        """)
        for device in SEED_DEVICES:
            connection.execute("""
                INSERT OR IGNORE INTO devices
                (device_id, name, device_type, ip_address, status, location)
                VALUES (?, ?, ?, ?, ?, ?)
            """, device)


@asynccontextmanager
async def lifespan(app: FastAPI):
    init_db()
    yield


app = FastAPI(title="NetPulse API", lifespan=lifespan)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.middleware("http")
async def request_context(request: Request, call_next):
    request_id = request.headers.get("X-Request-ID", str(uuid.uuid4()))
    response = await call_next(request)
    response.headers["X-Request-ID"] = request_id
    logger.info(json.dumps({"event": "request", "request_id": request_id, "method": request.method, "path": request.url.path}))
    return response


@app.get("/devices", response_model=list[Device])
def list_devices(
    search: str | None = Query(default=None),
    status: Literal["online", "offline"] | None = Query(default=None),
    device_type: Literal["router", "switch", "server"] | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=1000),
    offset: int = Query(default=0, ge=0),
):
    conditions: list[str] = []
    parameters: list[object] = []

    if search:
        term = f"%{search.strip()}%"
        conditions.append("(name LIKE ? OR ip_address LIKE ?)")
        parameters.extend([term, term])
    if status:
        conditions.append("status = ?")
        parameters.append(status)
    if device_type:
        conditions.append("device_type = ?")
        parameters.append(device_type)

    sql = "SELECT device_id, name, device_type, ip_address, status, location FROM devices"
    if conditions:
        sql += " WHERE " + " AND ".join(conditions)
    sql += " ORDER BY device_id ASC LIMIT ? OFFSET ?"
    parameters.extend([limit, offset])

    with get_connection() as connection:
        rows = connection.execute(sql, parameters).fetchall()
    return [dict(row) for row in rows]


@app.get("/analytics/devices")
def analytics_devices():
    return device_analytics(get_connection)


@app.post("/devices", response_model=Device, status_code=201)
def create_device(device: DeviceCreate):
    with get_connection() as connection:
        existing = connection.execute(
            "SELECT 1 FROM devices WHERE device_id = ? OR ip_address = ?",
            (device.device_id, device.ip_address),
        ).fetchone()
        if existing:
            raise HTTPException(status_code=409, detail="A device with this ID or IP address already exists")

        connection.execute("""
            INSERT INTO devices (device_id, name, device_type, ip_address, status, location)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (
            device.device_id,
            device.name,
            device.device_type,
            device.ip_address,
            device.status,
            device.location,
        ))

    return device.model_dump()
