# NetPulse workspace instructions

- Preserve the FastAPI backend, SQLite database and React dashboard structure.
- Use `app/main.py` as the API implementation.
- Keep `GET /devices` and `POST /devices` response compatibility with the React client.
- Supported device types are router, switch and server.
- Device ID, name and IP address are required for registration.
- Preserve search, status, device_type, limit and offset query behavior.
- Do not add authentication, Docker, cloud services, pagination UI or status editing.
- Run `.venv/bin/python -m pytest tests/ -q` and `npm run build` after relevant changes.
