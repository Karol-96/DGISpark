from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .routers import onboarding, billing, meta_oauth, uploads, content, editor, admin, notifications, analytics

settings = get_settings()
app = FastAPI(title="ContentFactory API", version="0.1.0")

app.add_middleware(
    CORSMiddleware,
    allow_origin_regex=r"https?://(localhost(:\d+)?|[a-z0-9-]+\.trycloudflare\.com)",
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/health")
def health():
    return {"ok": True, "service": "contentfactory-api"}


app.include_router(onboarding.router)
app.include_router(billing.router)
app.include_router(meta_oauth.router)
app.include_router(uploads.router)
app.include_router(content.router)
app.include_router(editor.router)
app.include_router(admin.router)
app.include_router(notifications.router)
app.include_router(analytics.router)
