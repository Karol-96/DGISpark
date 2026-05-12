"""Brief Generator Agent — turns brand profile + client objective into editor brief."""
from __future__ import annotations

import uuid
from sqlalchemy.orm import Session

from ..models import BrandProfile, ContentRequest, Brief, ContentStatus
from ..services import ollama, audit
from ..config import get_settings

settings = get_settings()

SYSTEM = """You write tight, actionable briefs for short-form video editors. No fluff. Output valid JSON only."""

SCHEMA = """{
  "hook": "string (the first 1.5 seconds, written as on-screen + voiceover)",
  "structure": "string (3-5 bullet beats, newline separated)",
  "cta": "string (one short call-to-action)",
  "target_length_sec": "integer between 15 and 60",
  "music_vibe": "string (genre + tempo + mood, e.g. 'upbeat indie pop ~120bpm, optimistic')",
  "notes": "string (any brand-voice cautions, must-include, banned words)"
}"""


async def run(db: Session, content_request_id: uuid.UUID) -> Brief:
    req = db.get(ContentRequest, content_request_id)
    if not req:
        raise ValueError("content_request not found")
    profile = db.query(BrandProfile).filter_by(organization_id=req.organization_id).one_or_none()

    user = f"""Objective: {req.objective or req.title}
Target platforms: {', '.join(req.target_platforms or ['instagram'])}

Brand voice: {profile.brand_voice if profile else 'unknown'}
Audience: {profile.target_audience if profile else 'unknown'}
Pillars: {profile.content_pillars if profile else []}
Tone: {profile.tone_descriptors if profile else []}
"""

    with audit.agent_run(
        db,
        agent_name="brief_generator",
        organization_id=req.organization_id,
        model=settings.ollama_model,
        inputs={"content_request_id": str(req.id)},
    ) as run_row:
        result = await ollama.generate_json(SYSTEM, user, SCHEMA)
        run_row.outputs = result

        brief = db.query(Brief).filter_by(content_request_id=req.id).one_or_none()
        if not brief:
            brief = Brief(content_request_id=req.id)
            db.add(brief)
        brief.hook = result.get("hook")
        brief.structure = result.get("structure")
        brief.cta = result.get("cta")
        brief.target_length_sec = int(result.get("target_length_sec", 30))
        brief.music_vibe = result.get("music_vibe")
        brief.notes = result.get("notes")
        brief.generated_by_run_id = run_row.id

        req.status = ContentStatus.BRIEFED

    db.commit()
    db.refresh(brief)
    return brief
