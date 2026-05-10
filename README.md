<div align="center">

```
 ██████╗ ██████╗ ███████╗██████╗  █████╗ ████████╗██╗ ██████╗ ███╗   ██╗
██╔═══██╗██╔══██╗██╔════╝██╔══██╗██╔══██╗╚══██╔══╝██║██╔═══██╗████╗  ██║
██║   ██║██████╔╝█████╗  ██████╔╝███████║   ██║   ██║██║   ██║██╔██╗ ██║
██║   ██║██╔═══╝ ██╔══╝  ██╔══██╗██╔══██║   ██║   ██║██║   ██║██║╚██╗██║
╚██████╔╝██║     ███████╗██║  ██║██║  ██║   ██║   ██║╚██████╔╝██║ ╚████║
 ╚═════╝ ╚═╝     ╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝   ╚═╝   ╚═╝ ╚═════╝ ╚═╝  ╚═══╝
```

### **Full-Stack AI Operations & Monitoring Platform**
*Ingest. Classify. Alert. Monitor — in real time.*

---

[![FastAPI](https://img.shields.io/badge/FastAPI-0.110+-009688?style=flat-square&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-18+-61DAFB?style=flat-square&logo=react&logoColor=black)](https://react.dev/)
[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-15+-336791?style=flat-square&logo=postgresql&logoColor=white)](https://www.postgresql.org/)
[![Redis](https://img.shields.io/badge/Redis-Stream%20Fanout-DC382D?style=flat-square&logo=redis&logoColor=white)](https://redis.io/)
[![Docker](https://img.shields.io/badge/Docker-Compose-2496ED?style=flat-square&logo=docker&logoColor=white)](https://docs.docker.com/compose/)
[![Prometheus](https://img.shields.io/badge/Prometheus-Metrics-E6522C?style=flat-square&logo=prometheus&logoColor=white)](https://prometheus.io/)
[![SSE](https://img.shields.io/badge/SSE-Live%20Stream-6366F1?style=flat-square)]()
[![License](https://img.shields.io/badge/License-MIT-22C55E?style=flat-square)](LICENSE)
[![Status](https://img.shields.io/badge/Status-Production%20Ready-22C55E?style=flat-square)]()

</div>

---

## What is Operation SENTINEL?

**SENTINEL** is a production-grade AI operations and event monitoring platform built for engineering teams that need full-spectrum visibility into distributed systems — in real time.

It ingests raw operational events from any service, classifies them with a pluggable AI layer, raises graduated alerts, and surfaces everything through a live React dashboard backed by Server-Sent Events and Redis stream fanout.

```
┌───────────────────────────────────────────────────────────────────────────┐
│                         OPERATION SENTINEL                                │
│                                                                           │
│   INGEST ──► CLASSIFY ──► PERSIST ──► ALERT ──► STREAM ──► DASHBOARD     │
│                                                                           │
│   Any event   AI scoring   PostgreSQL   Graduated   SSE + Redis   Live    │
│   any source  + severity   + metadata   thresholds   fanout        UI     │
└───────────────────────────────────────────────────────────────────────────┘
```

> The AI classifier is intentionally **local and deterministic** out of the box. Swap `ai_classifier.py` with any hosted LLM or internal model when ready for production integration.

---

## Architecture

```mermaid
flowchart LR
    SRC[Event Sources\nServices / Simulator] --> API[FastAPI API]
    API --> CLS[AI Classifier]
    CLS --> PG[(PostgreSQL\nEvents + Alerts)]
    API --> REDIS[(Redis\nStream Fanout)]
    REDIS --> SSE[SSE /api/stream]
    SSE --> UI[React Dashboard]
    API --> METRICS[/metrics\nPrometheus]
    API --> HEALTH[/health]
    WORKER[Async Simulator\nWorker] --> API
    UI --> DASH[Dashboard Summary\nAlerts + Events]
```

### Layer Breakdown

| Layer | Technology | Responsibility |
|---|---|---|
| **Frontend** | React 18 · Vite · Tailwind · lucide-react | Live dashboard, alert views, event stream |
| **API Gateway** | FastAPI · Pydantic · Uvicorn | REST endpoints, SSE stream, orchestration |
| **AI Classification** | Pluggable `ai_classifier.py` | Event severity scoring and classification |
| **Persistence** | PostgreSQL · SQLAlchemy (async) | Events, alerts, metadata |
| **Live Fanout** | Redis Streams | Real-time SSE push to connected dashboards |
| **Observability** | Structured logs · `/metrics` | Prometheus-style metrics, operational tracing |
| **Simulation** | Async worker | Built-in event generator for dev and demo |
| **Runtime** | Docker Compose | Fully orchestrated, one-command startup |

---

## Quick Start

### 1 — Clone & Configure

```bash
git clone https://github.com/your-org/operation-sentinel.git
cd operation-sentinel
cp .env.example .env
```

PowerShell:

```powershell
Copy-Item .env.example .env
```

### 2 — Launch the Platform

```bash
docker compose up --build
```

The async event simulator starts automatically. The dashboard begins receiving live events within seconds of startup.

### 3 — Access

| Service | URL |
|---|---|
| **Live Dashboard** | http://localhost:5173 |
| **API Docs (Swagger)** | http://localhost:8000/docs |
| **Prometheus Metrics** | http://localhost:8000/metrics |
| **Health Check** | http://localhost:8000/health |

---

## API Reference

### Ingest & Query Events

```http
POST /api/events              # Ingest, classify, persist, and alert
GET  /api/events?limit=50     # Return recent events (paginated)
```

**Example — Ingest an operational event:**

```bash
curl -X POST http://localhost:8000/api/events \
  -H "Content-Type: application/json" \
  -d '{
    "source": "payments-worker",
    "event_type": "latency",
    "service": "payments",
    "environment": "production",
    "message": "p95 latency exceeded threshold",
    "payload": {
      "latency_ms": 1800,
      "region": "us-east-1"
    }
  }'
```

---

### Alerts

```http
GET /api/alerts                          # List all alerts
GET /api/alerts?severity=critical        # Filter by severity
GET /api/alerts?status=open              # Filter by status
```

---

### Dashboard & Observability

```http
GET /api/dashboard/summary    # Totals, recent activity, alert breakdown
GET /api/stream               # Server-Sent Events: live events and alerts
GET /metrics                  # Prometheus-style metrics export
GET /health                   # Service health: API, DB, Redis
```

---

## Event Processing Pipeline

```
Incoming Event (POST /api/events)
         │
         ▼
┌────────────────────┐
│   Pydantic Schema  │  ← Validation and contract enforcement
│   Validation       │
└────────┬───────────┘
         │
         ▼
┌────────────────────┐
│   AI Classifier    │  ← Severity scoring, event classification
│   ai_classifier.py │    (swap for LLM or internal model)
└────────┬───────────┘
         │
         ├──────────────────────────────────┐
         ▼                                  ▼
┌────────────────────┐           ┌─────────────────────┐
│   PostgreSQL       │           │   Alert Engine      │
│   Event record     │           │   Threshold rules   │
│   persisted        │           │   Alert raised      │
└────────────────────┘           └──────────┬──────────┘
                                            │
                                            ▼
                                 ┌─────────────────────┐
                                 │   Redis Stream      │
                                 │   Fanout to SSE     │
                                 └──────────┬──────────┘
                                            │
                                            ▼
                                 ┌─────────────────────┐
                                 │   React Dashboard   │
                                 │   Live update       │
                                 └─────────────────────┘
```

---

## Live Stream — SSE Architecture

```
┌──────────────┐    publish     ┌───────────┐    push     ┌──────────────┐
│  API Worker  │ ─────────────► │   Redis   │ ──────────► │  SSE Stream  │
│  /api/events │                │  Streams  │             │  /api/stream │
└──────────────┘                └───────────┘             └──────┬───────┘
                                                                  │
                                                          ┌───────▼───────┐
                                                          │ React Dashboard│
                                                          │  EventSource   │
                                                          └───────────────┘
```

> **Redis unavailability**: if Redis goes down, event ingest continues normally. SSE degrades to heartbeat-only until Redis recovers — no data is lost.

---

## Seed Fake Events

With the API running, inject synthetic events for testing or demo:

```bash
# Seed 50 events with 100ms delay between each
python scripts/seed_events.py --count 50 --delay 0.1

# Target a remote API
python scripts/seed_events.py --api-url http://localhost:8000 --count 100
```

---

## Project Structure

```
operation-sentinel/
├── backend/
│   └── app/
│       ├── core/              # Settings, logging, Prometheus metrics
│       ├── db/                # SQLAlchemy models, session, init
│       ├── repositories/      # Database access layer
│       ├── routes/            # FastAPI route modules
│       ├── schemas/           # Pydantic request/response contracts
│       ├── services/          # AI classifier, event ingest, Redis stream
│       └── workers/           # Async event simulator
├── frontend/
│   └── src/                   # React dashboard (components, views, hooks)
├── scripts/
│   └── seed_events.py         # Synthetic event seeder
├── docker-compose.yml
├── .env.example
└── README.md
```

---

## Local Development

### Backend

```powershell
cd backend
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Run only infrastructure via Docker while the backend runs locally:

```bash
docker compose up postgres redis
```

Set in your `.env` or shell:

```bash
DATABASE_URL=postgresql+asyncpg://sentinel:sentinel@localhost:5432/sentinel
REDIS_URL=redis://localhost:6379
```

---

### Frontend

```powershell
cd frontend
npm install
npm run dev
```

Point the frontend to your local backend:

```bash
VITE_API_BASE_URL=http://localhost:8000
```

---

## Troubleshooting

**Docker not starting**
Docker Desktop must be running before `docker compose up --build`. Confirm with `docker info`.

**Windows / OneDrive file watcher issues**
If the Vite dev server fails to watch files under OneDrive paths, run from a standard elevated terminal or use Docker Compose for the full stack.

**Frontend cannot reach the API**
The frontend defaults to `http://localhost:8000`. Set `VITE_API_BASE_URL` if the API is on a different host or port.

**SSE stream showing heartbeat only**
Redis is unavailable. Check `docker compose ps` and inspect Redis logs. Event ingest continues to work normally during Redis downtime.

---

## Production Notes

**AI Classifier**
The classifier in `backend/app/services/ai_classifier.py` is deterministic and local by design — safe for development and demo. Replace it with any hosted LLM endpoint, internal scoring model, or rules engine for production classification.

**Database Migrations**
Tables are created at startup via SQLAlchemy metadata for development simplicity. Add **Alembic** for production schema migration management.

**Observability**
The `/metrics` endpoint emits Prometheus-compatible metrics. Wire it to a Prometheus scrape target and connect Grafana for full operational dashboards.

---

## License

Distributed under the [MIT License](LICENSE).

---

<div align="center">

**Operation SENTINEL** — *Every event captured. Every anomaly surfaced. Nothing escapes.*

</div>
