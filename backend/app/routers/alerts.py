from operator import eq, ge, gt, le, lt
from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.deps import AuthContext, get_current_user, require_role
from app.models import AlertRule, AlertStatus, Notification, Role
from app.schemas import AlertRuleCreate, AlertRuleOut
from app.services.events import count_metric

router = APIRouter(prefix="/alerts", tags=["alerts"])
OPS = {">": gt, ">=": ge, "<": lt, "<=": le, "==": eq}


@router.get("", response_model=list[AlertRuleOut])
async def list_alerts(ctx: Annotated[AuthContext, Depends(get_current_user)], session: Annotated[AsyncSession, Depends(get_session)]):
    alerts = await session.scalars(select(AlertRule).where(AlertRule.organization_id == ctx.organization_id))
    return list(alerts)


@router.post("", response_model=AlertRuleOut)
async def create_alert(
    payload: AlertRuleCreate,
    ctx: Annotated[AuthContext, Depends(require_role(Role.analyst))],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    alert = AlertRule(organization_id=ctx.organization_id, webhook_url=str(payload.webhook_url) if payload.webhook_url else None, **payload.model_dump(exclude={"webhook_url"}))
    session.add(alert)
    await session.commit()
    await session.refresh(alert)
    return alert


@router.post("/{alert_id}/evaluate", response_model=AlertRuleOut)
async def evaluate_alert(
    alert_id: str,
    ctx: Annotated[AuthContext, Depends(require_role(Role.analyst))],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    alert = await session.get(AlertRule, alert_id)
    if not alert or alert.organization_id != ctx.organization_id:
        from app.core.errors import NotFoundError

        raise NotFoundError("Alert not found")
    value = await count_metric(ctx.organization_id, alert.metric_name, alert.window_minutes, session)
    if OPS[alert.operator](value, alert.threshold):
        alert.status = AlertStatus.triggered
        session.add(Notification(organization_id=ctx.organization_id, alert_rule_id=alert.id, message=f"{alert.name} triggered at {value}"))
    elif alert.status == AlertStatus.triggered:
        alert.status = AlertStatus.resolved
    await session.commit()
    await session.refresh(alert)
    return alert
