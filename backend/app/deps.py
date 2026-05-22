from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, Header
from fastapi.security import OAuth2PasswordBearer
from jose import JWTError
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import ForbiddenError
from app.core.security import decode_token, verify_password
from app.db import get_session
from app.models import APIKey, Membership, Role, User

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")

ROLE_ORDER = {
    Role.viewer: 10,
    Role.analyst: 20,
    Role.admin: 30,
    Role.owner: 40,
}


@dataclass(frozen=True)
class AuthContext:
    user: User
    organization_id: str
    role: Role


async def get_current_user(
    token: Annotated[str, Depends(oauth2_scheme)],
    session: Annotated[AsyncSession, Depends(get_session)],
) -> AuthContext:
    try:
        payload = decode_token(token)
    except JWTError as exc:
        raise ForbiddenError("Invalid or expired token") from exc
    if payload.get("type") != "access":
        raise ForbiddenError("Access token required")

    user = await session.get(User, payload["sub"])
    if not user or not user.is_active:
        raise ForbiddenError("User is inactive or no longer exists")

    membership = await session.scalar(
        select(Membership).where(
            Membership.user_id == user.id,
            Membership.organization_id == payload["org"],
        )
    )
    if not membership:
        raise ForbiddenError("User does not belong to this organization")
    return AuthContext(user=user, organization_id=membership.organization_id, role=membership.role)


def require_role(min_role: Role):
    async def dependency(ctx: Annotated[AuthContext, Depends(get_current_user)]) -> AuthContext:
        if ROLE_ORDER[ctx.role] < ROLE_ORDER[min_role]:
            raise ForbiddenError(f"{min_role.value} role or higher is required")
        return ctx

    return dependency


async def get_api_key_org(
    x_api_key: Annotated[str | None, Header(alias="X-API-Key")] = None,
    session: AsyncSession = Depends(get_session),
) -> str:
    if not x_api_key:
        raise ForbiddenError("X-API-Key header is required")

    keys = await session.scalars(select(APIKey).where(APIKey.is_active.is_(True)))
    for key in keys:
        if verify_password(x_api_key, key.key_hash):
            return key.organization_id
    raise ForbiddenError("Invalid API key")
