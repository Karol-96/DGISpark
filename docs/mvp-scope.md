# MVP Scope

## In (8–12 weeks)

- Client onboarding: signup → AI brand profile → plan select → Meta connect → cadence → first upload
- Plans: Starter ($399, 8 reels/mo), Growth ($799, 16 reels + 4 banners)
- Upload hub (raw video/photo), brief generation, editor workspace (Nepal)
- QA validator agent → client approvals → schedule → publish to Instagram + Facebook
- Caption & hook writer agent
- Basic analytics pull (reach, engagement) — no AI digest
- Single-admin ops dashboard (routing, QA queue, financial snapshot)
- Audit log (agent_runs append-only)
- Notifications (email via Resend, in-app SSE)

## Deferred to v2

- **TikTok publishing** — Content Posting API requires business verification, 4–8wk approval. Start app submission day-1.
- **Pro tier ($1,499)** — includes monthly shoot, depends on marketplace
- **Shoot marketplace** (AU photographers/videographers) — schema scaffolded, no UI
- **Weekly AI performance digest**
- **Multi-team accounts / agency white-label**
- **Auto-tagging of uploaded assets**
- **WebSockets** (SSE for MVP)

## Hard gates

- No auto-publish without client approval for first 90 days of any client relationship
- Contractor bookings blocked until ABN + insurance fields complete
- agent_runs table append-only at DB role level
