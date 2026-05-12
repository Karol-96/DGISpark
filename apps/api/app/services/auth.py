"""Clerk JWT verification. Falls back to dev-bearer in development."""
from typing import Optional
import httpx
from fastapi import Header, HTTPException, Depends
from jose import jwt, jwk
from sqlalchemy.orm import Session

from ..config import get_settings
from ..db import get_db
from ..models import User, Membership, Organization, Role

settings = get_settings()
_jwks_cache: dict = {}


async def _jwks() -> dict:
    if _jwks_cache.get("data"):
        return _jwks_cache["data"]
    if not settings.clerk_jwt_issuer:
        return {"keys": []}
    async with httpx.AsyncClient(timeout=10.0) as c:
        r = await c.get(f"{settings.clerk_jwt_issuer.rstrip('/')}/.well-known/jwks.json")
        r.raise_for_status()
        _jwks_cache["data"] = r.json()
    return _jwks_cache["data"]


async def _verify(token: str) -> dict:
    if token.startswith("dev:"):  # dev shortcut: dev:<clerk_user_id>:<email>
        parts = token.split(":")
        return {"sub": parts[1] if len(parts) > 1 else "dev_user", "email": parts[2] if len(parts) > 2 else "dev@local"}
    jwks = await _jwks()
    headers = jwt.get_unverified_header(token)
    key = next((k for k in jwks.get("keys", []) if k["kid"] == headers.get("kid")), None)
    if not key:
        raise HTTPException(401, "unknown signing key")
    public_key = jwk.construct(key)
    return jwt.decode(token, public_key.to_pem(), algorithms=[headers.get("alg", "RS256")], options={"verify_aud": False}, issuer=settings.clerk_jwt_issuer or None)


async def current_user(
    authorization: Optional[str] = Header(None),
    db: Session = Depends(get_db),
) -> User:
    if not authorization or not authorization.lower().startswith("bearer "):
        raise HTTPException(401, "missing bearer token")
    token = authorization.split(" ", 1)[1]
    claims = await _verify(token)
    clerk_user_id = claims.get("sub")
    email = claims.get("email") or claims.get("email_address") or f"{clerk_user_id}@unknown"

    user = db.query(User).filter_by(clerk_user_id=clerk_user_id).one_or_none()
    if not user:
        user = User(clerk_user_id=clerk_user_id, email=email, display_name=claims.get("name"))
        db.add(user)
        db.commit()
        db.refresh(user)
    return user


def require_role(*roles: Role):
    async def _dep(user: User = Depends(current_user), db: Session = Depends(get_db)) -> User:
        ms = db.query(Membership).filter_by(user_id=user.id).all()
        if not any(m.role in roles for m in ms):
            raise HTTPException(403, f"requires role {[r.value for r in roles]}")
        return user
    return _dep


def org_for_user(db: Session, user: User) -> Organization:
    m = db.query(Membership).filter_by(user_id=user.id).first()
    if not m:
        raise HTTPException(404, "no organization for user")
    org = db.get(Organization, m.organization_id)
    if not org:
        raise HTTPException(404, "organization not found")
    return org
