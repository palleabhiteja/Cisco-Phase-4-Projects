import pytest

from app.main import get_connection, init_db
from scripts.demo_alerts import DEMO_ALERTS, cleanup, seed


def test_seed_is_repeatable_and_cleanup_preserves_other_data():
    init_db()
    with get_connection() as connection:
        before = connection.execute("SELECT * FROM devices ORDER BY device_id").fetchall()
        connection.execute("INSERT INTO alerts VALUES (?, ?, ?, ?, ?)",
                           ("existing", "RTR-103", "warning", "Existing alert", "2026-01-01T00:00:00Z"))
        assert seed(connection) == seed(connection)
        assert connection.execute("SELECT COUNT(*) FROM alerts").fetchone()[0] == 5
        assert connection.execute("SELECT COUNT(*) FROM alerts WHERE device_id = 'RTR-103'").fetchone()[0] == 3
        assert cleanup(connection) == 4
        assert cleanup(connection) == 0
        assert connection.execute("SELECT id FROM alerts").fetchone()[0] == "existing"
        assert [tuple(row) for row in connection.execute("SELECT * FROM devices ORDER BY device_id")] == [tuple(row) for row in before]


def test_seed_rejects_non_demo_id_collision():
    init_db()
    with get_connection() as connection:
        connection.execute("INSERT INTO alerts VALUES (?, ?, ?, ?, ?)",
                           (DEMO_ALERTS[0][0], "RTR-103", "warning", "User alert", "2026-01-01T00:00:00Z"))
        with pytest.raises(ValueError):
            seed(connection)
        assert cleanup(connection) == 0
        assert connection.execute("SELECT message FROM alerts").fetchone()[0] == "User alert"


def test_seed_requires_existing_device():
    init_db()
    with get_connection() as connection:
        connection.execute("DELETE FROM devices")
        with pytest.raises(ValueError, match="existing device"):
            seed(connection)