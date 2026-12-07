from sqlalchemy import Column, MetaData, String, Table, and_, case, create_engine, func, or_, select
from sqlalchemy.pool import NullPool

metadata = MetaData()
devices = Table(
    "devices", metadata,
    Column("device_id", String, primary_key=True),
    Column("name", String),
    Column("device_type", String),
    Column("status", String),
)
alerts = Table(
    "alerts", metadata,
    Column("id", String, primary_key=True),
    Column("device_id", String),
    Column("severity", String),
    Column("message", String),
    Column("created_at", String),
)


def device_analytics(connection_factory):
    engine = create_engine("sqlite://", creator=connection_factory, poolclass=NullPool)
    count = func.count(alerts.c.id)
    grouped = select(
        devices.c.device_type,
        devices.c.status,
        func.count().label("count"),
    ).group_by(devices.c.device_type, devices.c.status).order_by(devices.c.device_type, devices.c.status)
    totals = select(
        func.count().label("total"),
        func.coalesce(func.sum(case((devices.c.status == "online", 1), else_=0)), 0).label("online"),
        func.coalesce(func.sum(case((devices.c.status == "offline", 1), else_=0)), 0).label("offline"),
    )
    per_device = select(
        devices.c.device_id, devices.c.name, count.label("alert_count"),
    ).select_from(devices.outerjoin(alerts, devices.c.device_id == alerts.c.device_id)).group_by(
        devices.c.device_id, devices.c.name,
    ).order_by(devices.c.device_id)
    repeated = select(
        devices.c.device_id, devices.c.name, count.label("alert_count"),
    ).select_from(devices.join(alerts, devices.c.device_id == alerts.c.device_id)).group_by(
        devices.c.device_id, devices.c.name,
    ).having(count > 1).order_by(count.desc(), devices.c.device_id)
    attention = select(devices.c.device_id).select_from(
        devices.outerjoin(alerts, devices.c.device_id == alerts.c.device_id),
    ).group_by(devices.c.device_id, devices.c.status).having(
        or_(devices.c.status == "offline", and_(devices.c.status == "online", count > 0)),
    ).subquery()
    recent = select(alerts).order_by(alerts.c.created_at.desc(), alerts.c.id.desc()).limit(10).subquery()
    latest = select(
        recent.c.id, recent.c.device_id, devices.c.name, recent.c.severity,
        recent.c.message, recent.c.created_at,
    ).select_from(recent.join(devices, recent.c.device_id == devices.c.device_id)).order_by(
        recent.c.created_at.desc(), recent.c.id.desc(),
    )
    with engine.connect() as connection:
        return {
            "devices": dict(connection.execute(totals).mappings().one()),
            "by_type_status": [dict(row) for row in connection.execute(grouped).mappings()],
            "total_alerts": connection.execute(select(func.count()).select_from(alerts)).scalar_one(),
            "devices_needing_attention": connection.execute(select(func.count()).select_from(attention)).scalar_one(),
            "alerts_per_device": [dict(row) for row in connection.execute(per_device).mappings()],
            "repeated_alert_devices": [dict(row) for row in connection.execute(repeated).mappings()],
            "latest_alerts": [dict(row) for row in connection.execute(latest).mappings()],
        }