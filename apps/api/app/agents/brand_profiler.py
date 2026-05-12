"""Brand Profiler Agent — the onboarding magic moment.

Pipeline:
  1. scrape website + (optional) public IG/FB
  2. extract dominant color palette from og:image
  3. compose prompt → local Ollama (gemma3:27b) with format=json
  4. persist BrandProfile + log AgentRun
"""
from __future__ import annotations

import uuid
from sqlalchemy.orm import Session

from ..models import BrandProfile, Organization
from ..services import ollama, scraper, audit
from ..config import get_settings

settings = get_settings()

SYSTEM_PROMPT = """You are a senior brand strategist generating a structured brand profile from web context.
Be specific, concrete, and concise. Avoid generic phrasing.
For an Australian SMB, calibrate tone for the local audience.
Output ONLY valid JSON, no prose, no markdown."""

SCHEMA_HINT = """{
  "brand_voice": "string (1-2 sentences, e.g. 'Warm, playful, neighbourhood-first')",
  "target_audience": "string (1-2 sentences, demographic + psychographic)",
  "content_pillars": ["3-5 short strings, e.g. 'Behind the kitchen', 'Customer stories'"],
  "tone_descriptors": ["4-6 single adjectives"],
  "competitor_hints": ["2-4 short strings or names if inferable"],
  "sample_caption": "string (2-3 line Instagram caption in this brand voice for a generic post)",
  "confidence": "number 0-1"
}"""


async def run(db: Session, organization_id: uuid.UUID) -> BrandProfile:
    org = db.get(Organization, organization_id)
    if not org:
        raise ValueError(f"organization {organization_id} not found")

    site = await scraper.fetch_website(org.website_url) if org.website_url else {"text": "", "title": "", "meta_description": "", "og_image": None}
    palette = await scraper.fetch_palette(site.get("og_image"))

    user_prompt = f"""Business: {org.name}
Industry: {org.industry or 'unknown'}
City: {org.city or 'unknown'}
Website: {org.website_url or 'none'}
Page title: {site.get('title','')}
Meta description: {site.get('meta_description','')}

Scraped content (truncated):
{site.get('text','')[:6000]}
"""

    with audit.agent_run(
        db,
        agent_name="brand_profiler",
        organization_id=org.id,
        model=settings.ollama_model,
        inputs={"website_url": org.website_url, "industry": org.industry, "city": org.city},
    ) as run_row:
        result = await ollama.generate_json(SYSTEM_PROMPT, user_prompt, SCHEMA_HINT)
        run_row.outputs = result

        profile = db.query(BrandProfile).filter_by(organization_id=org.id).one_or_none()
        if not profile:
            profile = BrandProfile(organization_id=org.id)
            db.add(profile)

        profile.brand_voice = result.get("brand_voice")
        profile.target_audience = result.get("target_audience")
        profile.content_pillars = result.get("content_pillars") or []
        profile.tone_descriptors = result.get("tone_descriptors") or []
        profile.competitor_hints = result.get("competitor_hints") or []
        profile.sample_caption = result.get("sample_caption")
        profile.color_palette = palette
        profile.confidence = float(result.get("confidence", 0.7))
        profile.source_urls = {"website": org.website_url, "og_image": site.get("og_image")}
        profile.generated_by_run_id = run_row.id

        org.onboarding_state = "brand_profile_ready"

    db.commit()
    db.refresh(profile)
    return profile
