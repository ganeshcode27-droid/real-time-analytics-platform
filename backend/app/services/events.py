from datetime import UTC, datetime, timedelta

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Event
from app.schemas import EventIn, MetricPoint, MetricSeries


async def ingest_events(org_id: str, events: list[EventIn], session: AsyncSession) -> int:
    rows = [
        Event(
            organization_id=org_id,
            source=event.source,
            name=event.name,
            user_ref=event.user_ref,
            properties=event.properties,
            timestamp=event.timestamp,
        )
        for event in events
    ]
    session.add_all(rows)
    await session.commit()
    return len(rows)


async def count_metric(org_id: str, metric_name: str, minutes: int, session: AsyncSession) -> int:
    since = datetime.now(UTC) - timedelta(minutes=minutes)
    return await session.scalar(
        select(func.count(Event.id)).where(
            Event.organization_id == org_id,
            Event.name == metric_name,
            Event.timestamp >= since,
        )
    ) or 0


async def metric_series(org_id: str, metric_name: str, hours: int, session: AsyncSession) -> MetricSeries:
    since = datetime.now(UTC) - timedelta(hours=hours)
    rows = await session.execute(
        select(Event.timestamp, func.count(Event.id))
        .where(Event.organization_id == org_id, Event.name == metric_name, Event.timestamp >= since)
        .group_by(Event.timestamp)
        .order_by(Event.timestamp)
    )
    return MetricSeries(
        metric_name=metric_name,
        points=[MetricPoint(bucket=timestamp, value=count) for timestamp, count in rows.all()],
    )
