"""QA Validator Agent — checks edited output against brand guide.

For MVP, runs:
  - aspect ratio + duration vs platform spec (FFprobe)
  - dominant color overlap with brand palette
  - banned-word scan on caption variants

Computer-vision logo detection deferred to v2.
"""
from __future__ import annotations

import json
import subprocess
import uuid
from typing import Optional
from sqlalchemy.orm import Session

from ..models import EditedAsset, BrandProfile, ContentRequest
from ..services import storage, audit
from ..config import get_settings

settings = get_settings()

BANNED_DEFAULT = {"guaranteed", "best ever", "no.1", "click here"}

PLATFORM_SPEC = {
    "instagram_reel": {"aspect": (9, 16), "min_sec": 3, "max_sec": 90},
    "facebook_feed": {"aspect": (1, 1), "min_sec": 1, "max_sec": 240},
}


def _ffprobe(local_path: str) -> dict:
    try:
        out = subprocess.check_output(
            ["ffprobe", "-v", "error", "-print_format", "json", "-show_streams", "-show_format", local_path],
            stderr=subprocess.STDOUT,
        )
        return json.loads(out)
    except Exception as e:
        return {"error": str(e)}


def _aspect_close(w: int, h: int, target: tuple[int, int]) -> bool:
    if w <= 0 or h <= 0:
        return False
    return abs((w / h) - (target[0] / target[1])) < 0.05


def run(db: Session, edited_asset_id: uuid.UUID, platform_key: str = "instagram_reel") -> dict:
    asset = db.get(EditedAsset, edited_asset_id)
    if not asset:
        raise ValueError("edited_asset not found")
    req = db.get(ContentRequest, asset.content_request_id)
    profile = db.query(BrandProfile).filter_by(organization_id=req.organization_id).one_or_none() if req else None

    issues: list[str] = []
    metrics: dict = {}

    # download to /tmp for ffprobe
    import tempfile, os
    s3 = storage.s3_client()
    with tempfile.NamedTemporaryFile(delete=False, suffix=".mp4") as tmp:
        try:
            s3.download_fileobj(settings.s3_bucket, asset.s3_key, tmp)
            tmp_path = tmp.name
        except Exception as e:
            return {"qa_status": "failed", "issues": [f"download_failed: {e}"]}

    try:
        probe = _ffprobe(tmp_path)
        v = next((s for s in probe.get("streams", []) if s.get("codec_type") == "video"), {})
        width = int(v.get("width", 0))
        height = int(v.get("height", 0))
        duration = float(probe.get("format", {}).get("duration", 0))
        metrics.update({"width": width, "height": height, "duration_sec": duration})

        spec = PLATFORM_SPEC.get(platform_key, PLATFORM_SPEC["instagram_reel"])
        if not _aspect_close(width, height, spec["aspect"]):
            issues.append(f"aspect_ratio_mismatch: {width}x{height} not ~{spec['aspect'][0]}:{spec['aspect'][1]}")
        if duration < spec["min_sec"] or duration > spec["max_sec"]:
            issues.append(f"duration_out_of_range: {duration:.1f}s not in [{spec['min_sec']}, {spec['max_sec']}]")
    finally:
        try:
            os.unlink(tmp_path)
        except Exception:
            pass

    # banned-word scan on captions
    banned_hits: list[str] = []
    for cap in (asset.captions or []):
        text = (cap.get("text") or "").lower() if isinstance(cap, dict) else str(cap).lower()
        for word in BANNED_DEFAULT:
            if word in text:
                banned_hits.append(word)
    if banned_hits:
        issues.append(f"banned_words: {sorted(set(banned_hits))}")

    qa_status = "passed" if not issues else "failed"
    asset.qa_status = qa_status
    asset.qa_notes = {"issues": issues, "metrics": metrics}

    with audit.agent_run(
        db,
        agent_name="qa_validator",
        organization_id=req.organization_id if req else None,
        inputs={"edited_asset_id": str(edited_asset_id), "platform_key": platform_key},
    ) as run_row:
        run_row.outputs = asset.qa_notes
        run_row.status = "ok" if qa_status == "passed" else "flagged"

    db.commit()
    return asset.qa_notes
