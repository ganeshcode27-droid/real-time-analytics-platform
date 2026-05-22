from datetime import datetime
from typing import Any, Literal

from pydantic import BaseModel, EmailStr, Field, HttpUrl

from app.models import AlertStatus, Role


class SignupRequest(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)
    full_name: str = Field(min_length=2, max_length=160)
    organization_name: str = Field(min_length=2, max_length=160)


class LoginRequest(BaseModel):
    email: EmailStr
    password: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    user_id: str
    organization_id: str
    role: Role


class InviteCreate(BaseModel):
    email: EmailStr
    role: Role = Role.viewer


class InviteOut(BaseModel):
    id: str
    email: EmailStr
    role: Role
    token: str
    expires_at: datetime


class APIKeyCreate(BaseModel):
    name: str = Field(min_length=2, max_length=120)


class APIKeyOut(BaseModel):
    id: str
    name: str
    key: str | None = None
    is_active: bool


class EventIn(BaseModel):
    name: str = Field(min_length=1, max_length=160)
    source: str = Field(default="api", max_length=80)
    user_ref: str | None = Field(default=None, max_length=160)
    properties: dict[str, Any] = Field(default_factory=dict)
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class EventBatchIn(BaseModel):
    events: list[EventIn] = Field(min_length=1, max_length=500)


class IngestionResult(BaseModel):
    accepted: int
    organization_id: str


class DashboardCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    is_public: bool = False
    refresh_seconds: int = Field(default=60, ge=30, le=300)


class DashboardOut(BaseModel):
    id: str
    name: str
    is_public: bool
    refresh_seconds: int


class WidgetCreate(BaseModel):
    title: str = Field(min_length=2, max_length=160)
    chart_type: Literal["line", "bar", "pie", "kpi", "table"]
    metric_name: str = Field(min_length=1, max_length=160)
    time_range: Literal["1h", "24h", "7d", "30d"] = "24h"
    layout: dict[str, Any] = Field(default_factory=dict)


class WidgetOut(WidgetCreate):
    id: str
    dashboard_id: str


class AlertRuleCreate(BaseModel):
    name: str = Field(min_length=2, max_length=160)
    metric_name: str = Field(min_length=1, max_length=160)
    operator: Literal[">", ">=", "<", "<=", "=="]
    threshold: int
    window_minutes: int = Field(default=10, ge=1, le=1440)
    webhook_url: HttpUrl | None = None


class AlertRuleOut(BaseModel):
    id: str
    name: str
    metric_name: str
    operator: str
    threshold: int
    window_minutes: int
    status: AlertStatus


class ReportScheduleCreate(BaseModel):
    dashboard_id: str
    cadence: Literal["daily", "weekly", "monthly"]
    recipients: list[EmailStr] = Field(min_length=1)


class ReportScheduleOut(BaseModel):
    id: str
    dashboard_id: str
    cadence: str
    recipients: list[str]
    is_active: bool


class MetricPoint(BaseModel):
    bucket: datetime
    value: int


class MetricSeries(BaseModel):
    metric_name: str
    points: list[MetricPoint]
