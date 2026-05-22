from typing import Annotated

from fastapi import APIRouter, Depends, Response
from sqlalchemy.ext.asyncio import AsyncSession

from app.db import get_session
from app.deps import AuthContext, require_role
from app.models import Role
from app.schemas import APIKeyCreate, APIKeyOut, InviteCreate, InviteOut, LoginRequest, SignupRequest, TokenResponse
from app.services.auth import create_api_key, create_invite, login, revoke_api_key, signup

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/signup", response_model=TokenResponse)
async def signup_route(payload: SignupRequest, response: Response, session: Annotated[AsyncSession, Depends(get_session)]):
    token_response, refresh = await signup(payload, session)
    response.set_cookie("refresh_token", refresh, httponly=True, secure=False, samesite="lax")
    return token_response


@router.post("/login", response_model=TokenResponse)
async def login_route(payload: LoginRequest, response: Response, session: Annotated[AsyncSession, Depends(get_session)]):
    token_response, refresh = await login(payload.email, payload.password, session)
    response.set_cookie("refresh_token", refresh, httponly=True, secure=False, samesite="lax")
    return token_response


@router.post("/invites", response_model=InviteOut)
async def invite_route(
    payload: InviteCreate,
    ctx: Annotated[AuthContext, Depends(require_role(Role.admin))],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    invite = await create_invite(ctx.organization_id, payload.email, payload.role, session)
    return invite


@router.post("/api-keys", response_model=APIKeyOut)
async def create_api_key_route(
    payload: APIKeyCreate,
    ctx: Annotated[AuthContext, Depends(require_role(Role.admin))],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    return await create_api_key(ctx.organization_id, payload.name, session)


@router.delete("/api-keys/{key_id}", status_code=204)
async def revoke_api_key_route(
    key_id: str,
    ctx: Annotated[AuthContext, Depends(require_role(Role.admin))],
    session: Annotated[AsyncSession, Depends(get_session)],
):
    await revoke_api_key(ctx.organization_id, key_id, session)
