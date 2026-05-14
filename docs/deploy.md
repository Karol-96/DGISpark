# Deploy

## Demo preview (cloudflared quick tunnel)

Free, anonymous, ephemeral. The URL dies when the tunnel process dies.

```bash
cd apps/web && pnpm install && pnpm dev &
cloudflared tunnel --url http://localhost:3000 --no-autoupdate
```

Grab the `*.trycloudflare.com` URL from the cloudflared log.

The web app boots in **demo mode** when `NEXT_PUBLIC_CLERK_PUBLISHABLE_KEY` is unset:
- Skips ClerkProvider + auth middleware
- `useApi()` returns mocked data with a small simulated latency
- Sign-in / sign-up pages link directly to `/onboarding`

## Production (Vercel + Railway)

| Component | Host | Notes |
|---|---|---|
| Next.js web | Vercel | Free tier fine for low traffic. Set env vars (Clerk, `NEXT_PUBLIC_API_URL`). |
| FastAPI api | Railway | Use Dockerfile. Add Postgres + Redis as Railway plugins. |
| Celery worker | Railway | Same image, command override: `celery -A app.worker worker -B`. |
| Postgres | Railway plugin | Inject `DATABASE_URL`. |
| Redis | Railway plugin | Inject `REDIS_URL`. |
| Object storage | Cloudflare R2 (free tier) | S3-compatible. Replace MinIO env vars. |
| LLM | Local Ollama via cloudflared named tunnel | Or swap to Groq (`OPENAI_BASE_URL` style). |
| Email | Resend free tier | 100/day. |

### Required external accounts

- **Vercel** — for web hosting
- **Railway** — for api + worker + db + redis
- **Cloudflare** — R2 + named tunnel for Ollama
- **Clerk** — auth (free up to 10k MAU)
- **Stripe** — AU entity, AUD prices
- **Meta** — business app + IG content publishing (2-6 week review)
- **Resend** — transactional email

### Token-based deploy (no browser logins)

```bash
export VERCEL_TOKEN=...
export RAILWAY_TOKEN=...

# api
cd apps/api && railway up --service api

# web
cd apps/web && vercel deploy --prod --token $VERCEL_TOKEN
```

## Hard gates retained in any deploy

- `agent_runs` table append-only
- 90-day manual-approval requirement before any auto-publish
- Encrypted-at-rest platform tokens (AES-GCM)
