# NetPulse Django

An independent Django implementation of the NetPulse device-monitoring scenario. It uses Django ORM, the default local SQLite database, Django Admin, server-rendered templates, and an idempotent demo-data command. It does not import the earlier FastAPI/React application or its database.

## Setup

Python 3.12 or newer is recommended.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py check
python manage.py migrate
```

Windows PowerShell activation:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

`netpulse_django` is the project: it holds settings and top-level URL configuration. `devices` is the app: it owns the device model, Admin configuration, views, templates, and tests.

## Database and Admin

The project uses its own `db.sqlite3` at the workspace root. Apply migrations with `python manage.py migrate`. Check migration state with `python manage.py showmigrations devices`, and check for uncommitted model changes with `python manage.py makemigrations --check --dry-run`.

Create an administrator interactively; choose credentials privately when prompted:

```bash
python manage.py createsuperuser
```

Start the local server with `python manage.py runserver 127.0.0.1:8085`, then visit <http://127.0.0.1:8085/admin/>. Django Admin provides device create, view, change, and delete operations.

## Dashboard and inventory

- Dashboard: <http://127.0.0.1:8085/>
- Device inventory and GET filters: <http://127.0.0.1:8085/devices/>
- Django Admin: <http://127.0.0.1:8085/admin/>

The dashboard totals and inventory are calculated from the database, so an unseeded database displays zeros. Add Device links to Django Admin’s device creation form.

## Seed data

Run the idempotent seed command twice to verify it does not duplicate or overwrite records:

```bash
python manage.py seed_devices
python manage.py seed_devices
```

On a fresh database the command creates 15 devices: 5 routers, 5 switches, 5 servers, 11 online, 4 offline, across 5 locations. Existing learner records are preserved; dashboard totals reflect all records in the database.

## ORM examples

```python
from devices.models import Device

Device.objects.all()
Device.objects.count()
Device.objects.filter(status=Device.Status.ONLINE)
Device.objects.filter(device_type=Device.DeviceType.ROUTER)
Device.objects.filter(location='Chennai')
Device.objects.filter(device_name__icontains='core')
```

`all()` builds a queryset for rows, `count()` asks the database for a count, and `filter()` adds SQL conditions. Querysets are evaluated when their results are needed; Django handles SQL generation and parameter binding.

## MTV request flow

Browser request -> URL route -> view -> model/ORM -> SQLite -> template -> browser response.

The URL configuration selects a view, the view queries `Device`, and Django renders the returned context through a template.

## Verification

```bash
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
```

Screenshot checklist: Admin Devices list with Add and Change actions; seeded dashboard totals; inventory search and status/type filters; the Add Device link opening the Admin form; first and second seed command output; passing tests.

## Screenshot evidence

The generated [NetPulse evidence PDF](evidence/netpulse-evidence.pdf) includes the seeded dashboard, complete inventory, and a combined Switch/Offline filter result. Individual captures are available in [evidence/](evidence/).