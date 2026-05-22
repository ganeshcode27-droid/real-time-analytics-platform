from datetime import UTC, datetime, timedelta
from secrets import token_urlsafe

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.errors import ConflictError, ForbiddenError, NotFoundError
from app.core.security import create_access_token, create_refresh_token, generate_api_key, hash_password, verify_password
from app.models import APIKey, Invite, Membership, Organization, Role, User
from app.schemas import APIKeyOut, SignupRequest, TokenResponse


async def signup(payload: SignupRequest, session: AsyncSession) -> tuple[TokenResponse, str]:
    existing = await session.scalar(select(User).where(User.email == payload.email.lower()))
    if existing:
        raise ConflictError("Email is already registered")

    org = Organization(name=payload.organization_name)
    user = User(
        email=payload.email.lower(),
        password_hash=hash_password(payload.password),
        full_name=payload.full_name,
    )
    session.add_all([org, user])
    await session.flush()
    membership = Membership(organization_id=org.id, user_id=user.id, role=Role.owner)
    session.add(membership)
    await session.commit()
    access = create_access_token(user.id, org.id, Role.owner.value)
    refresh = create_refresh_token(user.id, org.id)
    return TokenResponse(access_token=access, user_id=user.id, organization_id=org.id, role=Role.owner), refresh


async def login(email: str, password: str, session: AsyncSession) -> tuple[TokenResponse, str]:
    user = await session.scalar(select(User).where(User.email == email.lower()))
    if not user or not verify_password(password, user.password_hash):
        raise ForbiddenError("Invalid email or password")
    membership = await session.scalar(select(Membership).where(Membership.user_id == user.id))
    if not membership:
        raise ForbiddenError("User is not assigned to an organization")
    access = create_access_token(user.id, membership.organization_id, membership.role.value)
    refresh = create_refresh_token(user.id, membership.organization_id)
    return (
        TokenResponse(
            access_token=access,
            user_id=user.id,
            organization_id=membership.organization_id,
            role=membership.role,
        ),
        refresh,
    )


async def create_invite(org_id: str, email: str, role: Role, session: AsyncSession) -> Invite:
    invite = Invite(
        organization_id=org_id,
        email=email.lower(),
        role=role,
        token=token_urlsafe(32),
        expires_at=datetime.now(UTC) + timedelta(days=7),
    )
    session.add(invite)
    await session.commit()
    await session.refresh(invite)
    return invite


async def create_api_key(org_id: str, name: str, session: AsyncSession) -> APIKeyOut:
    raw_key, key_hash = generate_api_key()
    key = APIKey(organization_id=org_id, name=name, key_hash=key_hash)
    session.add(key)
    await session.commit()
    await session.refresh(key)
    return APIKeyOut(id=key.id, name=key.name, key=raw_key, is_active=key.is_active)


async def revoke_api_key(org_id: str, key_id: str, session: AsyncSession) -> None:
    key = await session.get(APIKey, key_id)
    if not key or key.organization_id != org_id:
        raise NotFoundError("API key not found")
    key.is_active = False
    key.revoked_at = datetime.now(UTC)
    await session.commit()
