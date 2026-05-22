from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import NotFoundError
from app.db import get_session
from app.deps import AuthContext, get_current_user, require_role
from app.models import Dashboard, Role, Widget
from app.schemas import DashboardCreate, DashboardOut, MetricSeries, WidgetCreate, WidgetOut
from app.services.events import metric_series

router = APIRouter(prefix="/dashboards", tags=["dashboards"])


@router.get("", response_model=list[DashboardOut])
async def list_dashboards(
    ctx: Annotated[AuthContext, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    dashboards = await session.scalars(select(Dashboard).where(Dashboard.organization_id == ctx.organization_id))
    return list(dashboards)


@router.post("", response_model=DashboardOut)
async def create_dashboard(
    payload: DashboardCreate,
    ctx: Annotated[AuthContext, Depends(require_role(Role.analyst))],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    dashboard = Dashboard(organization_id=ctx.organization_id, **payload.model_dump())
    session.add(dashboard)
    await session.commit()
    await session.refresh(dashboard)
    return dashboard


@router.post("/{dashboard_id}/widgets", response_model=WidgetOut)
async def create_widget(
    dashboard_id: str,
    payload: WidgetCreate,
    ctx: Annotated[AuthContext, Depends(require_role(Role.analyst))],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    dashboard = await session.get(Dashboard, dashboard_id)
    if not dashboard or dashboard.organization_id != ctx.organization_id:
        raise NotFoundError("Dashboard not found")
    widget = Widget(dashboard_id=dashboard_id, **payload.model_dump())
    session.add(widget)
    await session.commit()
    await session.refresh(widget)
    return widget


@router.get("/{dashboard_id}/widgets", response_model=list[WidgetOut])
async def list_widgets(
    dashboard_id: str,
    ctx: Annotated[AuthContext, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    dashboard = await session.get(Dashboard, dashboard_id)
    if not dashboard or dashboard.organization_id != ctx.organization_id:
        raise NotFoundError("Dashboard not found")
    widgets = await session.scalars(select(Widget).where(Widget.dashboard_id == dashboard_id))
    return list(widgets)


@router.get("/metrics/{metric_name}", response_model=MetricSeries)
async def dashboard_metric(
    metric_name: str,
    ctx: Annotated[AuthContext, Depends(get_current_user)],
    session: Annotated[AsyncSession, Depends(get_session)],
    hours: int = 24,
):
    return await metric_series(ctx.organization_id, metric_name, hours, session)
