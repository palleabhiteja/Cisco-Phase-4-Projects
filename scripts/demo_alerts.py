import argparse
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent.parent / "netpulse.db"
DEMO_ALERTS = (
    ("NETPULSE-HO7-DEMO-001", "critical", "[DEMO HO7] Device unreachable", "2026-12-01T10:00:00Z"),
    ("NETPULSE-HO7-DEMO-002", "warning", "[DEMO HO7] Repeated connectivity loss", "2026-12-01T10:05:00Z"),
    ("NETPULSE-HO7-DEMO-003", "warning", "[DEMO HO7] Interface error threshold", "2026-12-01T10:10:00Z"),
    ("NETPULSE-HO7-DEMO-004", "critical", "[DEMO HO7] Service health check failed", "2026-12-01T10:15:00Z"),
)


def seed(connection):
    device_ids = [row[0] for row in connection.execute("SELECT device_id FROM devices ORDER BY device_id")]
    if not device_ids:
        raise ValueError("At least one existing device is required")
    primary = "RTR-103" if "RTR-103" in device_ids else device_ids[0]
    others = [device_id for device_id in device_ids if device_id != primary]
    targets = [primary, primary, *(others[index % len(others)] for index in range(2))] if others else [primary] * 4
    for (alert_id, severity, message, created_at), device_id in zip(DEMO_ALERTS, targets):
        existing = connection.execute("SELECT message FROM alerts WHERE id = ?", (alert_id,)).fetchone()
        if existing and existing[0] != message:
            raise ValueError(f"Alert ID {alert_id} is already used by a non-demo alert")
        connection.execute(
            "INSERT OR IGNORE INTO alerts (id, device_id, severity, message, created_at) VALUES (?, ?, ?, ?, ?)",
            (alert_id, device_id, severity, message, created_at),
        )
    return [row[0] for row in DEMO_ALERTS]


def cleanup(connection):
    return sum(connection.execute("DELETE FROM alerts WHERE id = ? AND message = ?", (alert_id, message)).rowcount
               for alert_id, _, message, _ in DEMO_ALERTS)


def backup_database(path):
    timestamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    backup_path = path.with_name(f"{path.stem}.before-demo-{timestamp}-{uuid.uuid4().hex[:8]}.db")
    with sqlite3.connect(f"file:{path}?mode=ro", uri=True) as source:
        with sqlite3.connect(backup_path) as backup:
            source.backup(backup)
    return backup_path


def main():
    parser = argparse.ArgumentParser(description="Seed or remove only NetPulse Hands-on 7 demo alerts")
    parser.add_argument("--cleanup", action="store_true", help="remove the marked demo alerts")
    args = parser.parse_args()
    if not DB_PATH.is_file():
        parser.error(f"Database does not exist: {DB_PATH}")
    backup = backup_database(DB_PATH)
    print(f"Backup: {backup}")
    with sqlite3.connect(f"file:{DB_PATH}?mode=rw", uri=True) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        if args.cleanup:
            print(f"Removed demo alerts: {cleanup(connection)}")
        else:
            print(f"Demo alert IDs: {', '.join(seed(connection))}")


if __name__ == "__main__":
    main()