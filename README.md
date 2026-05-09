# Operation SENTINEL

Operation SENTINEL is a full-stack AI operations and monitoring platform. It ingests operational events, classifies them with a placeholder AI service, raises alerts, and displays live dashboards.

## Stack

- Backend: Python FastAPI
- Frontend: React, Vite, Tailwind CSS
- Database: PostgreSQL
- Cache and stream fanout: Redis
- Event simulation: async worker in the API service
- Observability: structured logs and Prometheus-style `/metrics`
- Runtime: Docker Compose

## Project Structure

```text
backend/
  app/
    core/            settings, logging, metrics
    db/              SQLAlchemy models/session/init
    repositories/    database access layer
    routes/          FastAPI route modules
    schemas/         Pydantic contracts
    services/        AI, event ingest, Redis stream services
    workers/         async event simulator
frontend/
  src/               React dashboard
scripts/
  seed_events.py     fake event seeder
```

## Quick Start

1. Copy environment defaults:

```bash
cp .env.example .env
```

PowerShell:

```powershell
Copy-Item .env.example .env
```

2. Start the platform:

```bash
docker compose up --build
```

3. Open the dashboard:

```text
http://localhost:5173
```

4. Open the API docs:

```text
http://localhost:8000/docs
```

The Docker Compose configuration enables the async simulator by default, so the dashboard should begin receiving events automatically.

## API Endpoints

- `POST /api/events` receives an operational event, classifies it, stores it, and may create an alert.
- `GET /api/events?limit=50` returns recent events.
- `GET /api/alerts` lists alerts, with optional `severity` and `status` filters.
- `GET /api/dashboard/summary` returns dashboard totals and recent activity.
- `GET /api/stream` streams event and alert updates using Server-Sent Events.
- `GET /metrics` returns Prometheus-style metrics.
- `GET /health` returns service health.

Example event:

```bash
curl -X POST http://localhost:8000/api/events \
  -H "Content-Type: application/json" \
  -d '{
    "source": "payments-worker",
    "event_type": "latency",
    "service": "payments",
    "environment": "production",
    "message": "p95 latency exceeded threshold",
    "payload": {"latency_ms": 1800, "region": "us-east-1"}
  }'
```

## Seed Fake Events

With the API running:

```bash
python scripts/seed_events.py --count 50 --delay 0.1
```

You can target another API URL:

```bash
python scripts/seed_events.py --api-url http://localhost:8000 --count 100
```

## Local Development

Backend:

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Frontend:

```powershell
cd frontend
npm install
npm run dev
```

When running outside Docker, point the backend at reachable PostgreSQL and Redis instances using `DATABASE_URL` and `REDIS_URL`.

## Troubleshooting

- Docker Desktop must be running before `docker compose up --build`.
- If Windows blocks the Vite dev server from reading files under OneDrive, rerun the command from a normal elevated terminal or use Docker Compose.
- The frontend expects the API at `http://localhost:8000` by default. Set `VITE_API_BASE_URL` if the API is hosted elsewhere.

## Notes

- The AI layer is intentionally deterministic and local. Replace `backend/app/services/ai_classifier.py` with a hosted LLM or internal classifier when integrating a production model.
- Tables are created at startup with SQLAlchemy metadata for simplicity. For production, add migrations with Alembic.
- Redis is used for live dashboard fanout. If Redis is unavailable, ingest still works but live SSE updates degrade to heartbeat-only until Redis returns.
