# Contributing

Thanks for your interest in ContentFactory. This is an early-stage project; everything is in flux.

## Workflow

1. Open an issue describing the change before large PRs.
2. Branch from `main`: `feat/...`, `fix/...`, `chore/...`.
3. Keep PRs small and focused.
4. Conventional commit style is appreciated but not enforced.

## Local development

See the [README](./README.md) for full quickstart. TL;DR:

```bash
docker compose -f infra/docker-compose.yml up -d
cd apps/api && python -m venv .venv && . .venv/bin/activate && pip install -r requirements.txt && alembic upgrade head && uvicorn app.main:app --reload &
cd apps/web && pnpm install && pnpm dev
ollama serve && ollama pull gemma3:27b
```

## Code style

- **Python**: type hints required, ruff/black-compatible formatting.
- **TypeScript**: strict mode, no `any` without a comment explaining why.
- **No secrets in commits.** `.env` is gitignored; only `.env.example` files belong in the repo.

## Reporting security issues

Email security@contentfactory.local instead of opening a public issue.
