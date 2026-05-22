from typing import Annotated

from fastapi import APIRouter, Depends
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.deps import AuthContext, get_current_user, require_role
from app.models import ReportSchedule, Role
from app.schemas import ReportScheduleCreate, ReportScheduleOut

router = APIRouter(prefix="/reports", tags=["reports"])


@router.get("/schedules", response_model=list[ReportScheduleOut])
async def list_report_schedules(ctx: Annotated[AuthContext, Depends(get_current_user)], session: Annotated[AsyncSession, Depends(get_session)]):
    schedules = await session.scalars(select(ReportSchedule).where(ReportSchedule.organization_id == ctx.organization_id))
    return [
        ReportScheduleOut(
            id=s.id,
            dashboard_id=s.dashboard_id,
            cadence=s.cadence,
            recipients=[email.strip() for email in s.recipients.split(",")],
            is_active=s.is_active,
        )
        for s in schedules
    ]


@router.post("/schedules", response_model=ReportScheduleOut)
async def create_report_schedule(
    payload: ReportScheduleCreate,
    ctx: Annotated[AuthContext, Depends(require_role(Role.analyst))],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    schedule = ReportSchedule(
        organization_id=ctx.organization_id,
        dashboard_id=payload.dashboard_id,
        cadence=payload.cadence,
        recipients=",".join(payload.recipients),
    )
    session.add(schedule)
    await session.commit()
    await session.refresh(schedule)
    return ReportScheduleOut(
        id=schedule.id,
        dashboard_id=schedule.dashboard_id,
        cadence=schedule.cadence,
        recipients=payload.recipients,
        is_active=schedule.is_active,
    )
