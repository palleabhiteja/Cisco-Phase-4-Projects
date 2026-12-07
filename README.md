# Project 6: React Device Management

NetPulse is a FastAPI, SQLite and React TypeScript device management dashboard.

## Run

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m uvicorn app.main:app --reload

cd frontend
npm install
npm run dev
```

- API: http://127.0.0.1:8000
- Swagger: http://127.0.0.1:8000/docs
- Dashboard: http://localhost:5173

## Features

- Register devices through `POST /devices`
- Search by device name or IP address
- Filter by status and device type
- Combined server-side search and filters
- Full-inventory summary cards
- Responsive React dashboard

## Device registration schema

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

## Validation

```bash
.venv/bin/python -m pytest tests/ -q
cd frontend && npm run build
```
