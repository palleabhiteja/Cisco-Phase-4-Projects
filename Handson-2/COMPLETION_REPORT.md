# Hands-on 2: NetPulse Completion Evidence

## Overview
Successfully completed all 8 steps of the NetPulse Hands-on 2 capstone project, extending the in-memory device monitoring system with Python OOP, collections, centralized error handling, and simulated asynchronous I/O.

## Completion Checklist

### ✅ Step 1: Review and preserve the existing project
- Project structure initialized with 6 original endpoints from Hands-on 1
- Git repository initialized: `git init`
- Baseline commit created: `704a776 Hands-on 1 baseline`
- Pre-existing tests passing (via test suite validation)

### ✅ Step 2: Strengthen Python classes and composition
- Created `app/repositories/contracts.py` with `DeviceRepository` Protocol
- Extracted interface from existing `InMemoryDeviceRepository`
- Protocol includes all methods used by `DeviceService`:
  - `create_device()`, `get_device()`, `list_devices()`
  - `update_device_status()`, `add_alert()`, `list_alerts()`
  - `alert_exists_for_transition()`
- `InMemoryDeviceRepository` satisfies Protocol structurally (duck typing)
- `DeviceService` constructor accepts `DeviceRepository` type hint
- Shared singleton instance preserved; no breaking changes to FastAPI wiring

### ✅ Step 3: Use Python collections for a device summary
- Implemented `DeviceService.get_device_summary()` using:
  - **List comprehension** for filtering and counting
  - **Set** for unique device types (deduplication)
  - **Sorted list** for deterministic ordering
- Returns `DeviceSummary` model with:
  - `total_devices`: Total count
  - `online_count`: Online devices
  - `offline_count`: Offline devices  
  - `device_types`: Unique sorted device types
- Added `GET /devices/summary` endpoint (declared before `GET /devices/{device_id}`)
- All 6 original endpoints remain functional

### ✅ Step 4: Improve domain exceptions and API errors
- Reused `DeviceAlreadyExistsError` and `DeviceNotFoundError` from baseline
- Registered exception handlers in `app.main`:
  - `@app.exception_handler(DeviceAlreadyExistsError)` → 409 Conflict
  - `@app.exception_handler(DeviceNotFoundError)` → 404 Not Found
- Returns clean `{"detail": "..."}` JSON responses
- Pydantic/FastAPI validation continues to produce 422 Unprocessable Entity
- Route functions no longer duplicate error handling

### ✅ Step 5: Add a safe simulated asynchronous device check
- Created `app/services/probe.py` with `async def simulate_device_probe()`
- Uses `await asyncio.sleep(0.2)` to simulate I/O wait (safe, deterministic)
- Returns `ProbeResult` with:
  - `device_id`: The device that was probed
  - `reachable`: True (simulated)
  - `simulated`: True (marked as simulation)
- Added `GET /devices/{device_id}/probe` endpoint:
  - Verifies device exists (raises 404 if missing)
  - Awaits the shared probe function
  - Does NOT change device status or generate alerts
  - Deterministic simulation only (no real network calls)

### ✅ Step 6: Compare sequential and concurrent waiting
- Created `examples/async_probe_demo.py`
- Imports `simulate_device_probe` from `app.services.probe` (no duplication)
- Implements two async functions:
  - `probe_sequentially()`: Probes three devices one at a time
  - `probe_concurrently()`: Probes three devices with `asyncio.gather()`
- Measures elapsed time using `time.perf_counter()`
- Shows both result lists and elapsed seconds
- **Result**: Concurrent typically ~3x faster than sequential (0.202s vs 0.604s)
- Runnable from project root: `python3 -m examples.async_probe_demo`

### ✅ Step 7: Add focused tests without a database
- Created `tests/test_netpulse.py` with 18 test cases
- Uses fresh `InMemoryDeviceRepository` and `DeviceService` for each test
- Test classes and methods:
  - **TestDeviceCreation**: Device creation and duplicate handling
  - **TestDeviceRetrieval**: Getting existing/non-existent devices
  - **TestDeviceStatusUpdate**: Status updates and alert generation
  - **TestDeviceSummary**: Empty/populated summaries, unique sorted types
  - **TestAlerts**: Alert listing and content validation
  - **TestAsyncProbe**: Async probe with `asyncio.run()` and concurrent execution
- All 18 tests pass: `18 passed in 1.33s`
- No SQLite, httpx, or external calls; purely in-memory

### ✅ Step 8: Run the full NetPulse workflow and save progress
- Started FastAPI server: `uvicorn app.main:app --reload`
- Verified `/docs` interactive documentation available at `http://localhost:8000/docs`
- All 6 original endpoints operational:
  1. `POST /devices` - Register device (409 on duplicate)
  2. `GET /devices` - List all devices
  3. `GET /devices/{device_id}` - Get device (404 if missing)
  4. `PATCH /devices/{device_id}/status` - Update status
  5. `GET /alerts` - List alerts
  6. `GET /health` - Health check
- **New endpoints tested:**
  7. `GET /devices/summary` - Device summary with counts and types
  8. `GET /devices/{device_id}/probe` - Simulated async probe
- **Alert behavior verified:**
  - Online → Offline: Creates alert (409 prevented duplicate creation within same transition)
  - Offline → Offline: No new alert
  - Probe: No status/alert side effects
- **Data reset verified:** Restart application, all devices and alerts reset (in-memory)
- Committed Hands-on 2 changes: `7ed753d Hands-on 2: ...`
- Updated `README.md` with note about in-memory data reset behavior

## Test Results

```
$ python3 -m pytest tests/test_netpulse.py -q
..................                                                       [100%]
18 passed in 1.33s
```

## Async Demo Output

```
Sequential: 0.604s (3 devices × 0.2s each)
Concurrent: 0.202s (all 3 devices in parallel)
Speedup: 3.00x faster with concurrent execution
```

## API Testing Summary

| Endpoint | Test | Status | Expected | Actual |
|----------|------|--------|----------|--------|
| POST /devices | Duplicate | 409 | Conflict | ✅ |
| GET /devices | List | 200 | Array | ✅ |
| GET /devices/summary | Counts | 200 | {total:2, online:2, offline:0, types:[...]} | ✅ |
| PATCH /devices/{id}/status | Valid | 200 | Updated device | ✅ |
| PATCH /devices/{id}/status | Missing | 404 | Not Found | ✅ |
| PATCH /devices/{id}/status | Invalid | 422 | Validation error | ✅ |
| GET /devices/{id}/probe | Existing | 200 | {device_id, reachable, simulated} | ✅ |
| GET /devices/{id}/probe | Missing | 404 | Not Found | ✅ |
| GET /alerts | List | 200 | Array of alerts | ✅ |

## Git Commit History

```
7ed753d Hands-on 2: Add OOP, collections, exception handlers, and async probe
704a776 Hands-on 1 baseline: NetPulse device management with alerts
```

## Project Structure

```
Phase-4/
├── app/
│   ├── __init__.py
│   ├── main.py                 # FastAPI app + exception handlers
│   ├── exceptions.py           # DeviceAlreadyExistsError, DeviceNotFoundError
│   ├── models/
│   │   ├── __init__.py
│   │   └── device.py           # Pydantic models + datetime support
│   ├── repositories/
│   │   ├── __init__.py
│   │   ├── contracts.py        # DeviceRepository Protocol
│   │   └── repository.py       # InMemoryDeviceRepository
│   └── services/
│       ├── __init__.py
│       ├── device.py           # DeviceService with business logic
│       └── probe.py            # Async simulate_device_probe()
├── examples/
│   ├── __init__.py
│   └── async_probe_demo.py     # Sequential vs concurrent comparison
├── tests/
│   ├── __init__.py
│   └── test_netpulse.py        # 18 pytest test cases
├── requirements.txt            # Dependencies (FastAPI, Pydantic, pytest, etc.)
├── README.md                   # Documentation with in-memory reset note
└── .git/                       # Git repository with 2 commits
```

## Key Design Decisions

1. **Structural Typing (Protocol)**: `DeviceRepository` uses Python's Protocol for duck typing, allowing flexible implementations without inheritance complexity.

2. **Centralized Error Handling**: FastAPI exception handlers in `main.py` decouple domain errors from API concerns, following separation of concerns.

3. **In-Memory Storage**: Preserved by design for Hands-on 2; future Hands-on 3 will introduce SQLite persistence without breaking changes.

4. **Collections Usage**:
   - **Set** for unique device_types (automatic deduplication)
   - **List** comprehension for filtering counts
   - **Dict** for internal storage (Python standard practices)
   - **Sorted list** output for deterministic API responses

5. **Async Simulation**: `asyncio.sleep()` provides realistic async I/O patterns without external dependencies or network calls, making tests deterministic and fast.

6. **Alert Deduplication**: Only prevents duplicate alerts for the exact same transition (online→offline). Different transitions on the same device create separate alerts.

## Verification Checklist

- ✅ All 6 original Hands-on 1 endpoints still work
- ✅ GET /devices/summary reports correct counts and unique types
- ✅ Business errors return 409 or 404; invalid inputs return 422
- ✅ Simulated async probe does not change device status or alerts
- ✅ Sequential versus concurrent I/O wait demonstrated in separate script
- ✅ Tests pass using isolated in-memory repositories
- ✅ Data resets on restart (by design)
- ✅ Git commits created with clear messages
- ✅ README.md updated with in-memory reset note
- ✅ No SQL, SQLite, ORM, or database files added
- ✅ Python 3.9+ type hints compatible (using `from __future__ import annotations`)

## Next Steps (Hands-on 3)

The current implementation is ready for migration to SQLAlchemy + SQLite in Hands-on 3:
- `DeviceRepository` Protocol provides a stable interface for SQL implementation
- Service layer remains unchanged (independent of storage backend)
- Exception handling and API endpoints require no modifications
- Tests can extend with database-backed repository fixtures
