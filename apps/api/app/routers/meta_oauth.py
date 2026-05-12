"""Meta Login for Business OAuth — IG + FB token capture."""
import httpx
from urllib.parse import urlencode
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from ..config import get_settings
from ..db import get_db
from ..models import PlatformConnection, PlatformKind
from ..services.auth import current_user, org_for_user
from ..services.crypto import encrypt

settings = get_settings()
router = APIRouter(prefix="/api/auth/meta", tags=["meta"])

SCOPES = "pages_show_list,pages_read_engagement,pages_manage_posts,instagram_basic,instagram_content_publish,business_management"


@router.get("/start")
def start(user=Depends(current_user), db: Session = Depends(get_db)):
    org = org_for_user(db, user)
    url = "https://www.facebook.com/v20.0/dialog/oauth?" + urlencode({
        "client_id": settings.meta_app_id,
        "redirect_uri": settings.meta_redirect_uri,
        "scope": SCOPES,
        "state": str(org.id),
        "response_type": "code",
    })
    return {"url": url}


@router.get("/callback")
async def callback(code: str = Query(...), state: str = Query(...), db: Session = Depends(get_db)):
    async with httpx.AsyncClient(timeout=20.0) as client:
        tok = await client.get(
            "https://graph.facebook.com/v20.0/oauth/access_token",
            params={
                "client_id": settings.meta_app_id,
                "redirect_uri": settings.meta_redirect_uri,
                "client_secret": settings.meta_app_secret,
                "code": code,
            },
        )
        if tok.status_code >= 400:
            raise HTTPException(400, tok.text)
        access_token = tok.json()["access_token"]

        # exchange for long-lived token
        ll = await client.get(
            "https://graph.facebook.com/v20.0/oauth/access_token",
            params={
                "grant_type": "fb_exchange_token",
                "client_id": settings.meta_app_id,
                "client_secret": settings.meta_app_secret,
                "fb_exchange_token": access_token,
            },
        )
        long_token = ll.json().get("access_token", access_token)

        # fetch pages + IG business accounts
        pages = await client.get(
            "https://graph.facebook.com/v20.0/me/accounts",
            params={"access_token": long_token, "fields": "id,name,access_token,instagram_business_account{id,username}"},
        )
        pages_data = pages.json().get("data", [])

    saved = []
    for p in pages_data:
        # FB page connection
        db.add(PlatformConnection(
            organization_id=state,
            platform=PlatformKind.FACEBOOK,
            external_account_id=p["id"],
            display_name=p.get("name"),
            access_token_encrypted=encrypt(p["access_token"]),
            meta={"page_id": p["id"]},
        ))
        ig = p.get("instagram_business_account")
        if ig:
            db.add(PlatformConnection(
                organization_id=state,
                platform=PlatformKind.INSTAGRAM,
                external_account_id=ig["id"],
                display_name=ig.get("username"),
                access_token_encrypted=encrypt(p["access_token"]),  # IG uses page token
                meta={"page_id": p["id"], "ig_user_id": ig["id"]},
            ))
        saved.append(p.get("name"))
    db.commit()
    return {"connected": saved}
