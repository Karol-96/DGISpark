"""Caption & Hook Writer — 5 caption variants + 3 hook overlays per post."""
from __future__ import annotations

import uuid
from sqlalchemy.orm import Session

from ..models import EditedAsset, ContentRequest, BrandProfile
from ..services import ollama, audit
from ..config import get_settings

settings = get_settings()

SYSTEM = """You write Instagram/Facebook captions and on-screen hook text in a specific brand voice.
Output valid JSON only. Captions include 3-6 relevant hashtags suitable for an Australian audience."""

SCHEMA = """{
  "captions": [
    {"text": "string", "hashtags": ["#string", "..."]}
  ],
  "hooks": ["3 short on-screen overlay phrases, <=8 words each"]
}"""


async def run(db: Session, edited_asset_id: uuid.UUID) -> dict:
    asset = db.get(EditedAsset, edited_asset_id)
    if not asset:
        raise ValueError("edited_asset not found")
    req = db.get(ContentRequest, asset.content_request_id)
    profile = db.query(BrandProfile).filter_by(organization_id=req.organization_id).one_or_none() if req else None

    user = f"""Objective: {req.title if req else ''}
Brand voice: {profile.brand_voice if profile else 'unknown'}
Audience: {profile.target_audience if profile else 'unknown'}
City: (AU)
Produce 5 distinct caption variants and 3 hook overlay phrases."""

    with audit.agent_run(
        db,
        agent_name="caption_writer",
        organization_id=req.organization_id if req else None,
        model=settings.ollama_model,
        inputs={"edited_asset_id": str(edited_asset_id)},
    ) as run_row:
        result = await ollama.generate_json(SYSTEM, user, SCHEMA)
        run_row.outputs = result
        asset.captions = result.get("captions", [])
    db.commit()
    return result
