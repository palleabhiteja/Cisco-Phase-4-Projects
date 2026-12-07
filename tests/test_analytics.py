from fastapi.testclient import TestClient

from app.main import app, get_connection, init_db


def test_empty_analytics():
    init_db()
    with get_connection() as connection:
        connection.execute("DELETE FROM devices")
    response = TestClient(app).get("/analytics/devices")
    assert response.status_code == 200
    assert response.json() == {
        "devices": {"total": 0, "online": 0, "offline": 0},
        "by_type_status": [], "total_alerts": 0, "devices_needing_attention": 0, "alerts_per_device": [],
        "repeated_alert_devices": [], "latest_alerts": [],
    }


def test_analytics_grouping_joins_and_latest():
    init_db()
    with get_connection() as connection:
        connection.execute("DELETE FROM devices")
        connection.executemany(
            "INSERT INTO devices VALUES (?, ?, ?, ?, ?, ?)",
            [("R1", "Router", "router", "10.0.0.1", "offline", None),
             ("S1", "Switch", "switch", "10.0.0.2", "online", None),
             ("S2", "Switch 2", "switch", "10.0.0.3", "offline", None)],
        )
        connection.executemany(
            "INSERT INTO alerts VALUES (?, ?, ?, ?, ?)",
            [("A1", "R1", "warning", "First", "2026-01-01T00:00:00Z"),
             ("A2", "R1", "critical", "Second", "2026-01-02T00:00:00Z"),
             ("A3", "S1", "warning", "Third", "2026-01-03T00:00:00Z")],
        )
    response = TestClient(app).get("/analytics/devices", headers={"X-Request-ID": "analytics-test"})
    assert response.status_code == 200
    assert response.headers["X-Request-ID"] == "analytics-test"
    data = response.json()
    assert data["devices"] == {"total": 3, "online": 1, "offline": 2}
    assert data["by_type_status"] == [
        {"device_type": "router", "status": "offline", "count": 1},
        {"device_type": "switch", "status": "offline", "count": 1},
        {"device_type": "switch", "status": "online", "count": 1},
    ]
    assert data["total_alerts"] == 3
    assert data["devices_needing_attention"] == 3
    assert [row["alert_count"] for row in data["alerts_per_device"]] == [2, 1, 0]
    assert data["repeated_alert_devices"] == [{"device_id": "R1", "name": "Router", "alert_count": 2}]
    assert [alert["id"] for alert in data["latest_alerts"]] == ["A3", "A2", "A1"]


def test_latest_alerts_are_limited_and_ties_are_stable():
    init_db()
    with get_connection() as connection:
        connection.executemany(
            "INSERT INTO alerts VALUES (?, ?, ?, ?, ?)",
            [(f"A{index:02}", "RTR-103", "warning", "Alert", "2026-01-01T00:00:00Z")
             for index in range(11)],
        )
    data = TestClient(app).get("/analytics/devices").json()
    assert data["total_alerts"] == 11
    assert [alert["id"] for alert in data["latest_alerts"]] == [f"A{index:02}" for index in range(10, 0, -1)]