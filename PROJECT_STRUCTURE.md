# NetPulse Project Structure - Hands-on 2

```
Phase-4/
│
├── app/                          # Main application package
│   ├── __init__.py
│   ├── main.py                   # FastAPI application (8 endpoints, 2 exception handlers)
│   ├── exceptions.py             # DeviceAlreadyExistsError, DeviceNotFoundError
│   │
│   ├── models/                   # Pydantic data models
│   │   ├── __init__.py
│   │   └── device.py             # Device, DeviceCreate, DeviceSummary, Alert, ProbeResult
│   │
│   ├── repositories/             # Storage abstraction layer
│   │   ├── __init__.py
│   │   ├── contracts.py          # DeviceRepository Protocol (interface)
│   │   └── repository.py         # InMemoryDeviceRepository (implementation)
│   │
│   └── services/                 # Business logic layer
│       ├── __init__.py
│       ├── device.py             # DeviceService (CRUD + summary + alerts)
│       └── probe.py              # Async probe simulation
│
├── examples/                     # Demonstration scripts
│   ├── __init__.py
│   └── async_probe_demo.py       # Sequential vs concurrent I/O comparison
│
├── tests/                        # Test suite
│   ├── __init__.py
│   └── test_netpulse.py          # 18 pytest test cases
│
├── .git/                         # Git repository (2 commits)
├── requirements.txt              # Python dependencies
├── README.md                     # API documentation + usage guide
├── COMPLETION_REPORT.md          # Detailed completion evidence
└── PROJECT_STRUCTURE.md          # This file
```

## File Descriptions

### Application Core

| File | Purpose | Key Classes/Functions |
|------|---------|----------------------|
| `app/main.py` | FastAPI application, exception handlers | `app`, `create_device()`, `get_device()`, `list_devices()`, `update_device_status()`, `get_devices_summary()`, `probe_device()`, `list_alerts()`, `health()` |
| `app/exceptions.py` | Domain exception classes | `DeviceAlreadyExistsError`, `DeviceNotFoundError` |

### Models

| File | Purpose | Key Classes |
|------|---------|------------|
| `app/models/device.py` | Pydantic data models | `Device`, `DeviceCreate`, `DeviceStatusUpdate`, `DeviceSummary`, `Alert`, `ProbeResult` |

### Repository Layer

| File | Purpose | Key Classes/Methods |
|------|---------|-------------------|
| `app/repositories/contracts.py` | Interface definition (Protocol) | `DeviceRepository` (abstract protocol) |
| `app/repositories/repository.py` | In-memory storage implementation | `InMemoryDeviceRepository` with methods: `create_device()`, `get_device()`, `list_devices()`, `update_device_status()`, `add_alert()`, `list_alerts()`, `alert_exists_for_transition()` |

### Service Layer

| File | Purpose | Key Classes/Methods |
|------|---------|-------------------|
| `app/services/device.py` | Business logic and rules | `DeviceService`: `create_device()`, `get_device()`, `list_devices()`, `update_device_status()`, `list_alerts()`, `get_device_summary()` |
| `app/services/probe.py` | Async I/O simulation | `simulate_device_probe()` (async function) |

### Examples & Tests

| File | Purpose | Key Functions/Classes |
|------|---------|----------------------|
| `examples/async_probe_demo.py` | Demo of sequential vs concurrent I/O | `probe_sequentially()`, `probe_concurrently()`, `main()` |
| `tests/test_netpulse.py` | Comprehensive test suite | `TestDeviceCreation`, `TestDeviceRetrieval`, `TestDeviceStatusUpdate`, `TestDeviceSummary`, `TestAlerts`, `TestAsyncProbe` |

## Layer Architecture

```
┌─────────────────────────────────────────────────────┐
│          FastAPI Routes (app/main.py)              │
│    POST/GET/PATCH endpoints with Pydantic models   │
└──────────────────┬──────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────┐
│         DeviceService (app/services/)              │
│    Business logic, collections, alert rules         │
└──────────────────┬──────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────┐
│    DeviceRepository Protocol (contracts.py)        │
│    Abstract interface - storage agnostic            │
└──────────────────┬──────────────────────────────────┘
                   │
┌──────────────────▼──────────────────────────────────┐
│  InMemoryDeviceRepository (app/repositories/)      │
│    Implementation: in-memory dicts/lists            │
└─────────────────────────────────────────────────────┘
```

## Key Design Patterns

### 1. Protocol (Structural Typing)
- `DeviceRepository` is a Protocol, not an abstract base class
- Allows duck typing without inheritance
- Repository implementations just need matching methods
- Easy to swap for SQLAlchemy in Hands-on 3

### 2. Dependency Injection
- `DeviceService` accepts repository as constructor parameter
- Tests provide fresh repositories via fixtures
- Production uses shared singleton instance

### 3. Exception Handling
- Domain exceptions raised from service layer
- Centralized mapping to HTTP responses in `main.py`
- Pydantic validation separate (422 responses)

### 4. Collections Usage
- **Set** for unique device types (automatic dedup)
- **List comprehension** for filtering and counting
- **Sorted list** for deterministic output
- **Dict** for efficient O(1) lookups

### 5. Async/Await
- Demonstrate non-blocking I/O patterns
- `asyncio.sleep()` simulates network latency
- `asyncio.gather()` enables concurrent execution
- No real network calls or external dependencies

## Development Workflow

```bash
# Install dependencies
pip install -r requirements.txt

# Run tests
python3 -m pytest tests/test_netpulse.py -q

# Start server
python3 -m uvicorn app.main:app --reload

# Test async performance
python3 -m examples.async_probe_demo

# Check git history
git log --oneline
```

## API Contract Examples

### Request/Response: Create Device
```json
POST /devices
{
  "device_id": "RTR-101",
  "name": "Branch Router",
  "device_type": "router",
  "ip_address": "192.168.10.1",
  "status": "online"
}
→ 201 Created
{
  "device_id": "RTR-101",
  "name": "Branch Router",
  "device_type": "router",
  "ip_address": "192.168.10.1",
  "status": "online"
}
```

### Request/Response: Get Summary
```json
GET /devices/summary
→ 200 OK
{
  "total_devices": 2,
  "online_count": 1,
  "offline_count": 1,
  "device_types": ["router", "switch"]
}
```

### Request/Response: Probe Device
```json
GET /devices/RTR-101/probe
→ 200 OK
{
  "device_id": "RTR-101",
  "reachable": true,
  "simulated": true
}
```

## Error Responses

| Status | Trigger | Response |
|--------|---------|----------|
| 201 | Successful device creation | Device object |
| 200 | Successful GET/PATCH | Device or Alert or Summary |
| 404 | Device not found | `{"detail": "Device with ID '...' not found"}` |
| 409 | Duplicate device | `{"detail": "Device with ID '...' already exists"}` |
| 422 | Invalid Pydantic data | Validation error details array |

## Testing Strategy

- **Unit tests**: Individual methods with fresh fixtures
- **Integration tests**: Full request/response cycle
- **Async tests**: Both `@pytest.mark.asyncio` and `asyncio.run()`
- **No mocking**: Real in-memory repository for determinism
- **Coverage**: CRUD operations, exceptions, alert rules, async execution

## Migration Path to Hands-on 3

1. Create `SQLAlchemyDeviceRepository` implementing `DeviceRepository` protocol
2. Replace in-memory dicts with SQLAlchemy ORM models
3. Update `InMemoryDeviceRepository` fixture to use SQLite test database
4. No changes to `DeviceService` or API layer required
5. Exception handling and async probes remain unchanged

