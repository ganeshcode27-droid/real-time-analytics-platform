# Real-Time Analytics & Reporting Platform

Production-style assessment project for a multi-tenant analytics SaaS platform. It includes a FastAPI backend, a Next.js dashboard client, event ingestion, role-based access, dashboard widgets, alert rules, scheduled report configuration, and WebSocket scaffolding for live updates.

## Tech Stack

- Backend: FastAPI, SQLAlchemy 2.0 async, Pydantic v2, JWT auth, Celery, Redis
- Frontend: Next.js 14 App Router, React, TypeScript, Tailwind CSS, Recharts
- Storage: SQLite for quick local development, PostgreSQL-ready via `DATABASE_URL`
- Workers: Celery and Celery Beat placeholders for alert evaluation and report generation

## Project Structure

```text
backend/
  app/
    core/          configuration, security, centralized errors
    routers/       API endpoints
    services/      business logic
    models.py      SQLAlchemy domain models
    schemas.py     Pydantic request/response contracts
    worker.py      Celery worker and scheduled tasks
  tests/
frontend/
  app/             Next.js application screens
  lib/             API helpers
docker-compose.yml
README.md
```

## Setup

### Backend

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
python -m pip install -r requirements.txt
copy .env.example .env
uvicorn app.main:app --reload
```

The API will run at `http://localhost:8000`. Interactive docs are available at `http://localhost:8000/docs`.

### Frontend

```bash
cd frontend
npm install
npm run dev
```

The app will run at `http://localhost:3000`.

### Optional Services

```bash
docker compose up -d
```

This starts PostgreSQL and Redis. To use PostgreSQL, set this in `backend/.env`:

```env
DATABASE_URL=postgresql+asyncpg://analytics:analytics@localhost:5432/analytics
REDIS_URL=redis://localhost:6379/0
```

## Environment Variables

| Variable | Purpose |
| --- | --- |
| `APP_NAME` | API display name |
| `ENVIRONMENT` | `development`, `staging`, or `production` |
| `DATABASE_URL` | Async SQLAlchemy database URL |
| `REDIS_URL` | Redis broker/cache URL |
| `JWT_SECRET` | Secret used to sign JWTs |
| `ACCESS_TOKEN_MINUTES` | Access token lifetime |
| `REFRESH_TOKEN_DAYS` | Refresh token lifetime |
| `CORS_ORIGINS` | Comma-separated allowed frontend origins |

## API Flow

1. Sign up with `POST /auth/signup`. This creates a user, an organization, and an owner membership.
2. Create an API key with `POST /auth/api-keys` using the access token.
3. Send events with `POST /ingest/event` or `POST /ingest/batch` using `X-API-Key`.
4. Create dashboards with `POST /dashboards`, then add widgets with `POST /dashboards/{dashboard_id}/widgets`.
5. Create alert rules with `POST /alerts` and evaluate them with `POST /alerts/{alert_id}/evaluate`.
6. Schedule dashboard reports with `POST /reports/schedules`.

## Rules And Regulations

### Authentication Rules

- Passwords must be at least 8 characters and are stored only as bcrypt hashes.
- Access tokens are short-lived JWTs and include user ID, organization ID, role, token type, and expiry.
- Refresh tokens are issued as HTTP-only cookies.
- In production, `JWT_SECRET` must be changed from the default and cookies should use `secure=True`.

### Multi-Tenancy Rules

- Every organization owns its dashboards, events, alerts, API keys, notifications, and reports.
- API queries must always filter by `organization_id`.
- Users can only access an organization if they have a membership row for that organization.
- Cross-organization resource access must return `403` or `404`.

### Role Rules

- Owner: full control of organization resources and team administration.
- Admin: can invite users, manage API keys, and manage analytics resources.
- Analyst: can create dashboards, widgets, alerts, and report schedules.
- Viewer: can read dashboards, metrics, alerts, and reports but cannot mutate them.

### Ingestion Rules

- API ingestion requires `X-API-Key`.
- Batch ingestion accepts up to 500 events per request.
- Events must include a valid event name and timestamp.
- Events are normalized into a shared event model with source, user reference, properties, and timestamp.
- Production deployments should add Redis-backed rate limits per organization and API key.

### Dashboard Rules

- Dashboard refresh interval must be between 30 and 300 seconds.
- Widget chart type must be one of `line`, `bar`, `pie`, `kpi`, or `table`.
- Widgets can only be attached to dashboards owned by the same organization.
- Public sharing should expose read-only dashboards only.

### Alert Rules

- Alert operators are limited to `>`, `>=`, `<`, `<=`, and `==`.
- Alert windows must be between 1 and 1440 minutes.
- Triggered alerts create in-app notifications.
- Muted alerts should not send outbound email or webhook notifications.
- Celery Beat is the intended production scheduler for recurring alert evaluation.

### Report Rules

- Report cadence must be `daily`, `weekly`, or `monthly`.
- Each report schedule must have at least one recipient.
- Report generation should run in a background worker.
- Generated report files should be immutable and retained according to the organization retention policy.

### Security Rules

- Never log passwords, raw API keys, refresh tokens, or JWT secrets.
- Raw API keys are shown only once at creation time.
- Use ORM query construction instead of raw SQL for tenant-scoped queries.
- Validate all inbound payloads with Pydantic schemas.
- Restrict CORS origins in production.

## Architecture Explanation

The backend follows a layered design:

- Routers receive HTTP/WebSocket requests and enforce authentication dependencies.
- Dependencies decode JWTs, verify roles, and resolve the active organization.
- Services contain business logic such as signup, API key creation, event ingestion, and metric aggregation.
- Models define the relational schema and indexing strategy.
- Schemas define public API contracts and keep validation close to the boundary.
- Workers hold background jobs for scheduled alert evaluation and report generation.

The frontend opens directly into the dashboard workspace. It shows KPI cards, a chart area, refresh controls, navigation, and a live event stream panel. It is intentionally operational instead of a marketing landing page.

## Testing

```bash
cd backend
pytest
```

Current test coverage includes the health endpoint. Recommended next tests:

- Signup and login flow
- Role guards for each protected endpoint
- API key creation and revocation
- Event ingestion and metric aggregation
- Alert triggering and notification creation

## Production Hardening Checklist

- Add Alembic migrations instead of startup table creation.
- Enable Redis-backed rate limiting.
- Replace placeholder Celery tasks with full alert/report services.
- Add email and Slack-compatible webhook delivery with retries.
- Add OpenTelemetry tracing and structured request correlation IDs.
- Add CI with lint, type check, tests, Docker build, and deployment.
- Add object storage for generated report artifacts.
