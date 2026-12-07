# NetPulse

NetPulse is a FastAPI and SQLite device inventory with a React dashboard. Device status is stored inventory data, not an active network probe.

## Dashboard

![NetPulse dashboard showing the seeded device inventory](dashboard.png)

## Run locally

From the project root on Linux or macOS:

```sh
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python scripts/seed_devices.py
python -m pytest -q
python -m uvicorn app.main:app --reload
```

On Windows, activate the virtual environment with `.\.venv\Scripts\Activate.ps1`. The seed script skips existing device names or IP addresses and never overwrites records. The SQLite database is stored at `netpulse.db` in the project root.

In a second terminal:

```sh
cd frontend
npm install
npm run build
npm run dev
```

Open the Vite URL printed in the terminal. The Vite development server proxies `/devices` to `http://127.0.0.1:8000`; the backend must be running. API documentation is available at `http://127.0.0.1:8000/docs`.

`GET /devices` returns all matching devices by default. It accepts `status`, `device_type`, `search`, `limit` (1-100), and `offset` (0 or greater). Results are ordered by device ID before pagination. Specifying an offset without a limit uses a page size of 50.