# NetPulse Hands-on 3: Submission Guide

## Project Location
`/Users/papalle/Desktop/Phase-4.1`

## Key Achievements

✓ **SQLite Persistence**: Device and alert data survives application restarts
✓ **SQLAlchemy Integration**: SQLAlchemy 2.x ORM with transaction management
✓ **Repository Pattern**: SQLAlchemyDeviceRepository implements DeviceRepository Protocol
✓ **Atomic Transactions**: Device status and alert saved together or rolled back together
✓ **Request-Scoped Sessions**: One session per request with auto-commit/rollback
✓ **Backward Compatible**: All Hands-on 2 tests still pass
✓ **Comprehensive Testing**: 29 tests with isolated temporary databases
✓ **CRUD Demonstration**: sqlite_crud_demo.py shows all operations
✓ **Data Persistence**: Verified across application restarts
✓ **Git Integration**: netpulse.db properly ignored

## Files to Review

### Core Implementation
- `app/db/database.py` - SQLAlchemy setup, session management
- `app/db/models.py` - DeviceRow and AlertRow ORM models
- `app/repositories/sqlalchemy_device_repository.py` - Database-backed repository
- `app/main.py` - FastAPI app with dependency injection

### Testing
- `tests/test_netpulse.py` - 29 comprehensive tests
  - 11 in-memory tests (Hands-on 2 compatibility)
  - 11 SQLite tests (Hands-on 3 new)
  - 7 async tests (preserved)

### Documentation
- `README.md` - Full documentation including ASGI/WSGI explanation
- `IMPLEMENTATION_SUMMARY.md` - Detailed implementation notes
- `.gitignore` - Database file exclusion

### Examples
- `examples/sqlite_crud_demo.py` - CRUD demonstration script

## Test Results

```
29 passed in 1.55s

Breakdown:
  • 11 in-memory tests (Hands-on 2)
  • 11 SQLite tests (Hands-on 3)
  • 7 async tests
```

## Verification Steps

### 1. Install Dependencies
```bash
cd /Users/papalle/Desktop/Phase-4.1
python3 -m pip install -r requirements.txt
```

### 2. Run Tests
```bash
python3 -m pytest -q
```

Expected: `29 passed`

### 3. Run CRUD Demo
```bash
python3 -m examples.sqlite_crud_demo
```

Expected: Shows Create, Read, Update, Delete operations with persistence

### 4. Start Application
```bash
python3 -m uvicorn app.main:app --reload
```

Then visit: http://127.0.0.1:8000/docs

### 5. Swagger Walkthrough
Follow these steps in Swagger UI:

1. **POST /devices**: Create RTR-101 (online)
2. **POST /devices**: Create SW-102 (online)
3. **GET /devices/summary**: Verify total_devices=2, online_count=2
4. **PATCH /devices/RTR-101/status**: Change to offline
5. **GET /alerts**: Verify 1 alert created
6. **PATCH /devices/RTR-101/status**: Change to offline again
7. **GET /alerts**: Verify still 1 alert (no duplicate)
8. **GET /devices/RTR-101/probe**: Simulate probe
9. **Stop Uvicorn** (Ctrl+C)
10. **Restart Uvicorn**: `python3 -m uvicorn app.main:app --reload`
11. **GET /devices**: Verify data persisted
12. **GET /alerts**: Verify alert persisted

## Git Commits

```
912f2ec Capstone Hands-on 3: SQLite persistence and runtime
5879ab8 Baseline: Hands-on 2 NetPulse in-memory implementation
```

View history:
```bash
cd /Users/papalle/Desktop/Phase-4.1
git log --oneline
git show 912f2ec
```

## Architecture

### Request Lifecycle
1. HTTP request arrives at FastAPI endpoint
2. `Depends(get_device_service)` creates SQLAlchemy session
3. Session created in `get_session()` generator
4. `SQLAlchemyDeviceRepository` uses same session
5. `DeviceService` orchestrates business logic
6. Database operations staged with `session.add()`/`flush()`
7. `session.commit()` on success (before response sent)
8. `session.rollback()` on exception
9. `session.close()` in finally
10. HTTP response sent

### Transaction Atomicity
- Device status update and alert creation in same transaction
- Both succeed or both rollback together
- No partial writes possible

### Database Schema
```sql
-- Devices table
CREATE TABLE devices (
    device_id VARCHAR PRIMARY KEY,
    name VARCHAR NOT NULL,
    device_type VARCHAR NOT NULL,
    ip_address VARCHAR NOT NULL,
    status VARCHAR NOT NULL
);

-- Alerts table
CREATE TABLE alerts (
    alert_id VARCHAR PRIMARY KEY,
    device_id VARCHAR NOT NULL,
    message VARCHAR NOT NULL,
    alert_type VARCHAR NOT NULL,
    timestamp DATETIME NOT NULL
);
```

## API Contracts (Unchanged from Hands-on 2)

| Method | Endpoint | Status | Notes |
|--------|----------|--------|-------|
| POST | /devices | 201/409 | Create device |
| GET | /devices | 200 | List all |
| GET | /devices/{id} | 200/404 | Get one |
| PATCH | /devices/{id}/status | 200/404 | Update status |
| GET | /alerts | 200 | List alerts |
| GET | /devices/{id}/probe | 200/404 | Simulate probe |
| GET | /health | 200 | Health check |
| GET | /devices/summary | 200 | Summary |

## Completion Checklist

- ✓ Existing Hands-on 1 and 2 API contracts remain unchanged
- ✓ SQLAlchemy models, engine and request-scoped sessions implemented
- ✓ SQLite-backed repository satisfies DeviceRepository Protocol
- ✓ Device status and alert saved/rolled back together
- ✓ Create, Read, Update, Delete demonstrated
- ✓ No public DELETE endpoint added
- ✓ Data persists across restarts
- ✓ Summary and probe behavior remain correct
- ✓ Tests use isolated SQLite databases
- ✓ Git ignores netpulse.db
- ✓ FastAPI, Uvicorn, ASGI and WSGI documented
- ✓ 29/29 tests passing
- ✓ All Hands-on 2 tests still pass

## Next Steps (Hands-on 4)

The foundation is ready for adding:
- Structured logging with Python logging module
- Request tracing with correlation IDs
- Log levels: DEBUG, INFO, WARNING, ERROR
- Logging middleware for automatic capture

Do NOT add logging to Hands-on 3.

## Support Files Generated

- `IMPLEMENTATION_SUMMARY.md` - Detailed implementation notes
- `SUBMISSION_GUIDE.md` - This file
- Original lab documentation (QUICKSTART.md, etc.)

## Questions?

Review the README.md for:
- Installation instructions
- API documentation
- Project structure
- ASGI/WSGI explanation
- Async support in FastAPI
