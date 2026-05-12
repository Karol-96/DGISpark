# DGISpark / ContentFactory

Vertically integrated content operations platform — Australian SMBs + creators ↔ Nepal-based editors + AU shooters. AI-assisted brand profiling, briefing, QA, scheduling, multi-platform publishing.

## Stack

- **web**: Next.js 14 (App Router) + TypeScript + Tailwind + shadcn/ui
- **api**: FastAPI + SQLAlchemy 2 + Alembic + Celery (Redis)
- **db**: Postgres 16
- **storage**: MinIO (S3-compatible) for dev
- **agents**: Local Ollama (`gemma3:27b` @ localhost:11434) — swappable to cloud later
- **auth**: Clerk (web) + JWT verification (api)
- **payments**: Stripe (AUD subscriptions)
- **publishing**: Meta Graph API (IG + FB) — TikTok deferred to v2

## Layout

```
apps/web        Next.js client + talent + admin UIs
apps/api        FastAPI HTTP + Celery workers + agents
packages/shared Zod schemas + TS types shared web↔api contracts
infra           docker-compose for Postgres/Redis/MinIO
docs            architecture, API approvals timeline, runbooks
```

## Quickstart

```bash
# 1. boot infra
docker compose -f infra/docker-compose.yml up -d

# 2. api
cd apps/api
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
alembic upgrade head
uvicorn app.main:app --reload --port 8000

# 3. worker (separate terminal)
cd apps/api && source .venv/bin/activate
celery -A app.worker worker --loglevel=info

# 4. web (separate terminal)
cd apps/web
pnpm install
pnpm dev

# 5. ollama (host)
ollama serve            # if not already running
ollama pull gemma3:27b
```

Open http://localhost:3000.

## MVP scope cuts

See `docs/mvp-scope.md`. TikTok, shoot marketplace, Pro tier shoots, weekly AI digest, multi-team accounts → v2.

## Critical day-1 long-poles

- Meta developer app submission (Instagram Content Publishing + Pages permissions) — weeks of review
- Stripe AU account verification
- Business verification with Meta (required for IG publishing at scale)

See `docs/api-approvals.md` for the checklist.
