# NetPulse Hands-on 2 - Quick Start Guide

## Installation

```bash
cd /Users/papalle/Desktop/Phase-4
pip install -r requirements.txt
```

## Run Tests

All 18 tests pass in ~1.3 seconds (no database, no external calls):

```bash
python3 -m pytest tests/test_netpulse.py -q
```

Expected output:
```
..................                                                       [100%]
18 passed in 1.33s
```

## Start the API Server

```bash
python3 -m uvicorn app.main:app --reload
```

Then visit:
- **Interactive API docs**: http://localhost:8000/docs
- **Health check**: http://localhost:8000/health

## Demo: Async Performance

See how concurrent I/O is ~3x faster than sequential:

```bash
python3 -m examples.async_probe_demo
```

Expected output shows:
- Sequential: ~0.6 seconds (3 devices × 0.2s each)
- Concurrent: ~0.2 seconds (all 3 devices in parallel)
- **Speedup: 3.00x**

## Quick API Test

Register devices, change status, and generate alerts:

```bash
# Create a router
curl -X POST http://localhost:8000/devices \
  -H "Content-Type: application/json" \
  -d '{"device_id":"RTR-101","name":"Router","device_type":"router","ip_address":"192.168.1.1","status":"online"}'

# Create a switch
curl -X POST http://localhost:8000/devices \
  -H "Content-Type: application/json" \
  -d '{"device_id":"SW-102","name":"Switch","device_type":"switch","ip_address":"192.168.1.2","status":"online"}'

# View summary
curl http://localhost:8000/devices/summary | python3 -m json.tool

# Change router to offline (creates alert)
curl -X PATCH http://localhost:8000/devices/RTR-101/status \
  -H "Content-Type: application/json" \
  -d '{"status":"offline"}'

# View alerts
curl http://localhost:8000/alerts | python3 -m json.tool

# Probe a device (simulation only, no side effects)
curl http://localhost:8000/devices/RTR-101/probe | python3 -m json.tool
```

## Project Layout

```
Phase-4/
├── app/                      # Main application
│   ├── main.py              # FastAPI app + 8 endpoints
│   ├── exceptions.py        # Domain errors
│   ├── models/              # Pydantic models
│   ├── repositories/        # DeviceRepository Protocol + implementation
│   └── services/            # Business logic + async probe
├── examples/                # Demonstration scripts
│   └── async_probe_demo.py  # Sequential vs concurrent comparison
├── tests/                   # Test suite (18 tests)
└── README.md               # Full documentation
```

## 8 API Endpoints

**Original (Hands-on 1):**
1. `POST /devices` - Register device (409 if exists)
2. `GET /devices` - List all devices
3. `GET /devices/{device_id}` - Get device (404 if missing)
4. `PATCH /devices/{device_id}/status` - Update status
5. `GET /alerts` - List alerts
6. `GET /health` - Health check

**New (Hands-on 2):**
7. `GET /devices/summary` - Device counts + unique types
8. `GET /devices/{device_id}/probe` - Simulated async probe

## Error Handling

| Status | When | Example |
|--------|------|---------|
| **409** | Duplicate device | POST same device twice |
| **404** | Device not found | GET/PATCH/probe missing device |
| **422** | Invalid data | PATCH with invalid status value |

## Important Notes

- **In-memory storage**: Data resets when server restarts (by design)
- **Async simulation**: Probe uses `asyncio.sleep()`, no real network calls
- **Collections usage**: Sets for unique types, lists for counts, sorted for determinism
- **Alert rule**: Only create alert when status changes online → offline (not duplicates)

## Git History

```
9df4044 Add comprehensive documentation for Hands-on 2 completion
7ed753d Hands-on 2: Add OOP, collections, exception handlers, and async probe
704a776 Hands-on 1 baseline: NetPulse device management with alerts
```

## Next Steps (Hands-on 3)

The `DeviceRepository` Protocol provides a stable interface for:
- SQLAlchemy ORM models
- SQLite database backend
- Transaction management
- No breaking changes to service layer or API

## Troubleshooting

**Tests fail?**
```bash
python3 -m pytest tests/test_netpulse.py -v
```

**Server won't start?**
```bash
# Check if port 8000 is in use
lsof -i :8000
# Kill process if needed: kill <PID>
```

**ModuleNotFoundError when running demo?**
```bash
# Make sure examples/__init__.py exists
touch examples/__init__.py
# Run from project root
python3 -m examples.async_probe_demo
```

**Want to see the architecture?**
```bash
cat PROJECT_STRUCTURE.md
```

**Full completion details?**
```bash
cat COMPLETION_REPORT.md
```
