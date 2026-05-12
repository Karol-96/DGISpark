"""Basic analytics pull — IG/FB insights per published post.

MVP returns recent published posts with platform IDs; insights enrichment
runs nightly via Celery (stub in worker.pull_analytics).
"""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import desc

from ..db import get_db
from ..models import ScheduledPost
from ..services.auth import current_user, org_for_user

router = APIRouter(prefix="/api/analytics", tags=["analytics"])


@router.get("/recent")
def recent(user=Depends(current_user), db: Session = Depends(get_db)):
    org = org_for_user(db, user)
    rows = db.query(ScheduledPost).filter_by(organization_id=org.id, status="published").order_by(desc(ScheduledPost.updated_at)).limit(50).all()
    return [{
        "id": str(r.id),
        "platform": r.platform.value,
        "scheduled_at": r.scheduled_at.isoformat(),
        "external_id": r.posted_external_id,
        "caption": r.caption,
    } for r in rows]
