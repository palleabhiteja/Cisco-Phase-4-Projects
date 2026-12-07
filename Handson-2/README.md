# NetPulse - Network Device Monitoring System

NetPulse is a FastAPI-based application for monitoring network devices and managing alerts with persistent SQLite storage.

## Features

- **Device Management**: Register, retrieve, and update network devices
- **Status Monitoring**: Track device status (online/offline) and generate alerts
- **Device Summary**: Get counts and unique device types using Python collections
- **Persistent Storage**: SQLite database for device and alert data
- **Simulated Async Probe**: Demonstrate async I/O without calling real network
- **Centralized Error Handling**: Domain exceptions mapped to HTTP status codes

## API Endpoints

### Health & Summary
- `GET /health` - Health check
- `GET /devices/summary` - Device summary with counts and types

### Device Management
- `POST /devices` - Register a new device (409 if duplicate)
- `GET /devices` - List all devices
- `GET /devices/{device_id}` - Get a device by ID (404 if not found)
- `PATCH /devices/{device_id}/status` - Update device status

### Alerts & Probe
- `GET /alerts` - List all alerts
- `GET /devices/{device_id}/probe` - Simulate async device probe (404 if not found)

## Persistence with SQLite

**Data persists across application restarts.** The application stores:
- Devices in the `devices` table
- Status changes and alerts in the `alerts` table

The SQLite database file (`netpulse.db`) is created automatically on first startup.

## Installation

```bash
pip install -r requirements.txt
```

## Running the Application

```bash
uvicorn app.main:app --reload
```

Then visit `http://localhost:8000/docs` for the interactive API documentation (Swagger UI).

## Running Tests

```bash
python -m pytest -q
```

Recorded results from 7 December 2026:
- [Full test run](tests/test-output.txt): collection stopped on an import error in `tests/test_device_service.py`.
- [API test run](tests/test-netpulse-output.txt): 29 tests passed.

To refresh these files, run the respective commands from the project root:

```bash
python3 -m pytest -q > tests/test-output.txt 2>&1
python3 -m pytest -q tests/test_netpulse.py > tests/test-netpulse-output.txt 2>&1
```

## Screenshots

These screenshots were captured from the running application using an isolated
database with two sample devices. The router was changed from online to offline
to generate an alert.

### Swagger API documentation
![NetPulse Swagger UI](screenshots/swagger-ui.png)

### Device summary response
![Device summary response](screenshots/device-summary.png)

### Alert response
![Alert response](screenshots/alerts.png)

## CRUD Demonstration

To see SQLite persistence in action with a temporary database:

```bash
python -m examples.sqlite_crud_demo
```

## Project Structure

```
Phase-4.1/
├── app/
│   ├── main.py                      # FastAPI application
│   ├── exceptions.py                # Domain exceptions
│   ├── models/
│   │   └── device.py                # Pydantic models
│   ├── repositories/
│   │   ├── contracts.py             # DeviceRepository Protocol
│   │   ├── repository.py            # InMemoryDeviceRepository
│   │   └── sqlalchemy_device_repository.py  # SQLAlchemyDeviceRepository
│   ├── services/
│   │   ├── device.py                # DeviceService business logic
│   │   └── probe.py                 # Simulated async probe
│   └── db/
│       ├── database.py              # SQLAlchemy setup
│       └── models.py                # ORM models (DeviceRow, AlertRow)
├── examples/
│   ├── async_probe_demo.py          # Sequential vs concurrent demo
│   └── sqlite_crud_demo.py          # CRUD operations demo
├── tests/
│   └── test_netpulse.py             # pytest test suite
└── requirements.txt
```

## Alert Rules

- When a device status changes from **online** to **offline**, an alert is created
- Duplicate status changes do not create duplicate alerts for the same transition
- Other status changes do not generate alerts

## Error Handling

- **409 Conflict**: Device already exists (POST /devices)
- **404 Not Found**: Device not found (GET, PATCH, or probe)
- **422 Unprocessable Entity**: Invalid request data (Pydantic validation)

## ASGI Server and Async Support

### Understanding the Runtime

**Uvicorn** is an ASGI (Asynchronous Server Gateway Interface) server that runs the **FastAPI** application.

**ASGI** (defined in PEP 3156) is an async-first interface for Python web applications. It enables:
- **Async endpoints** that handle concurrent I/O operations efficiently
- **Non-blocking request handling** using async/await syntax

**FastAPI** is built on ASGI and uses Starlette for routing and middleware. It supports both:
- **Async endpoints** (using `async def`) for concurrent operations
- **Sync endpoints** (using `def`) for simpler operations

### Synchronous Database Access in Async Context

In this lab, we use **SQLAlchemy 2.x** with synchronous queries (not SQLAlchemy's async support). This is acceptable for a learning lab where:
1. Database operations are fast (SQLite in-process)
2. The sync query context does not block other requests due to Uvicorn's threading model

For production systems with remote databases or frequent blocking I/O, consider:
- Using `sqlalchemy.ext.asyncio` for async ORM operations
- Using `asyncpg` or similar async database drivers
- Running sync operations in thread pools using `asyncio.to_thread()`

### WSGI vs ASGI

**WSGI** (Synchronous):
- Older Python web standard (PEP 3333)
- Request handler runs in a single thread to completion
- Each request blocks until all I/O completes
- Less efficient for I/O-bound operations

**ASGI** (Asynchronous):
- Modern Python web standard (PEP 3156)
- Multiple requests can be multiplexed on a single thread
- Async endpoints yield control during I/O, allowing other requests to run
- More efficient for I/O-bound operations and concurrent requests

This NetPulse application uses ASGI via Uvicorn and benefits from async support in the simulated probe endpoint.

## Hands-on Progression

- **Hands-on 1**: Domain models and in-memory repository
- **Hands-on 2**: FastAPI routes, exception handlers, and async probe
- **Hands-on 3** (this lab): SQLite persistence with SQLAlchemy, transaction handling, and isolated test databases
- **Future**: Structured logging and request tracing

## Running the Swagger Walkthrough

1. Start the application:
   ```bash
   uvicorn app.main:app --reload
   ```

2. Open http://127.0.0.1:8000/docs

3. Follow the walkthrough in the lab instructions:
   - Create two devices (RTR-101, SW-102)
   - Verify summary counts
   - Change RTR-101 status to offline and confirm alert
   - Probe RTR-101 and verify it doesn't change state
   - Restart Uvicorn and confirm devices and alerts persist

## Verification Checklist

- ✓ Existing Hands-on 1 and 2 API contracts preserved
- ✓ SQLAlchemy models and SQLite engine configured
- ✓ Request-scoped sessions with automatic commit/rollback
- ✓ SQLAlchemy repository satisfies DeviceRepository Protocol
- ✓ Device status and alert saved/rolled back together
- ✓ CRUD operations demonstrated (no public DELETE endpoint)
- ✓ Data persists across restarts
- ✓ Tests use isolated temporary SQLite databases
- ✓ netpulse.db ignored by Git
- ✓ ASGI/Uvicorn documented
