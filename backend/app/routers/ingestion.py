from typing import Annotated

from fastapi import APIRouter, Depends, UploadFile
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.deps import get_api_key_org
from app.schemas import EventBatchIn, EventIn, IngestionResult
from app.services.events import ingest_events

router = APIRouter(prefix="/ingest", tags=["ingestion"])


@router.post("/event", response_model=IngestionResult)
async def ingest_event(
    payload: EventIn,
    org_id: Annotated[str, Depends(get_api_key_org)],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    accepted = await ingest_events(org_id, [payload], session)
    return IngestionResult(accepted=accepted, organization_id=org_id)


@router.post("/batch", response_model=IngestionResult)
async def ingest_batch(
    payload: EventBatchIn,
    org_id: Annotated[str, Depends(get_api_key_org)],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    accepted = await ingest_events(org_id, payload.events, session)
    return IngestionResult(accepted=accepted, organization_id=org_id)


@router.post("/csv", response_model=IngestionResult)
async def ingest_csv(
    file: UploadFile,
    org_id: Annotated[str, Depends(get_api_key_org)],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    content = (await file.read()).decode("utf-8").splitlines()
    events: list[EventIn] = []
    for line in content[1:]:
        name, source, user_ref, timestamp = [part.strip() for part in line.split(",", maxsplit=3)]
        events.append(EventIn(name=name, source=source or "csv", user_ref=user_ref or None, timestamp=timestamp))
    accepted = await ingest_events(org_id, events, session)
    return IngestionResult(accepted=accepted, organization_id=org_id)
