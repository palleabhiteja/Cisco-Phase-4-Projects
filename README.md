# Project 7: Advanced SQLite Analytics

The existing SQLite database remains at `netpulse.db`. The `devices` table has
`device_id`, `name`, `device_type`, `ip_address`, `status`, and `location`.
The added `alerts` table has `id`, `device_id`, `severity`, `message`, and
`created_at`; `alerts.device_id` references `devices.device_id`.

## Run

```sh
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn app.main:app --reload
cd frontend
npm install
npm run dev
```

The API is at `http://127.0.0.1:8000/docs`; Vite proxies `/devices` and
`/analytics` to port 8000. To use a different backend, set
`NETPULSE_API_URL`, for example `NETPULSE_API_URL=http://127.0.0.1:8001 npm run dev -- --port 5174`.

`GET /analytics/devices` returns device totals, type/status groups, alert
totals, counts per device, repeated-alert devices, and up to ten latest alerts.
`devices_needing_attention` counts offline devices or online devices with an
alert. JOIN associates alerts with devices, LEFT JOIN retains devices without
alerts, GROUP BY counts each device's alerts, HAVING selects counts above one,
and the latest-alert subquery orders recent records before joining their names.

## Demo alerts

```sh
.venv/bin/python scripts/demo_alerts.py
.venv/bin/python scripts/demo_alerts.py --cleanup
.venv/bin/python -m pytest -q
cd frontend && npm run build
```

Each seed or cleanup run creates a timestamped SQLite backup before writing.
The seed inserts four marked, stable IDs and can be repeated without duplicates.
Cleanup deletes only those IDs with their exact demo messages; it does not
remove other alerts or devices. Keep backups outside source archives. Tests use
temporary databases, not the learner database.

To restore a backup, first stop every process using the database, then replace
`BACKUP.db` below with the backup you intend to restore and run the command
from the project directory. This replaces the current database contents,
including any changes made since that backup:

```sh
.venv/bin/python -c "import sqlite3; source=sqlite3.connect('file:BACKUP.db?mode=ro', uri=True); target=sqlite3.connect('netpulse.db'); source.backup(target); target.close(); source.close()"
```

SQLite's query plan for the left join used an automatic covering index on
`alerts.device_id`; latest alerts scanned the table and used a temporary sort.
No permanent index was added for the small demo dataset.

## Hands-on 7 evidence

- [Analytics dashboard](evidence/NetPulse_HO7_Dashboard.png)
- [Swagger analytics response](evidence/NetPulse_HO7_Swagger.png)
- [Passing pytest run](evidence/NetPulse_HO7_Pytest.png)

# NetPulse

NetPulse is a FastAPI, SQLite and React TypeScript device inventory dashboard.

## Run the backend

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn app.main:app --reload
```

- API: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/docs
- Devices: http://127.0.0.1:8000/devices

## Run the frontend

```bash
cd frontend
npm install
npm run dev
```

Open the Vite URL shown in the terminal, normally http://localhost:5173.

## API contract

Create a device with:

```json
{
  "device_id": "RTR-106",
  "name": "Chennai-Edge-Router",
  "device_type": "router",
  "ip_address": "192.168.80.10",
  "status": "online",
  "location": "Chennai"
}
```

Supported `GET /devices` query parameters:

- `search`: matches device name or IP address
- `status`: `online` or `offline`
- `device_type`: `router`, `switch`, or `server`
- `limit`: 1 to 1000
- `offset`: zero or greater

## Tests

```bash
.venv/bin/python -m pytest tests/ -q
cd frontend
npm run build
```
