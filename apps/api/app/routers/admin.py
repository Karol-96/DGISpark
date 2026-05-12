"""Admin ops endpoints."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from sqlalchemy import func

from ..db import get_db
from ..models import Organization, Subscription, ContentRequest, ContentStatus, EditorProfile, User, AgentRun, Role
from ..services.auth import require_role

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/clients")
def clients(_=Depends(require_role(Role.ADMIN)), db: Session = Depends(get_db)):
    orgs = db.query(Organization).all()
    out = []
    for o in orgs:
        sub = db.query(Subscription).filter_by(organization_id=o.id).one_or_none()
        pending = db.query(func.count(ContentRequest.id)).filter(
            ContentRequest.organization_id == o.id,
            ContentRequest.status == ContentStatus.AWAITING_APPROVAL,
        ).scalar()
        out.append({
            "id": str(o.id),
            "name": o.name,
            "onboarding_state": o.onboarding_state,
            "plan": sub.status if sub else None,
            "pending_approvals": int(pending or 0),
        })
    return out


@router.get("/qa-queue")
def qa_queue(_=Depends(require_role(Role.ADMIN)), db: Session = Depends(get_db)):
    rows = db.query(ContentRequest).filter(ContentRequest.status == ContentStatus.QA).all()
    return [{"id": str(r.id), "title": r.title, "org_id": str(r.organization_id)} for r in rows]


@router.get("/agent-runs")
def agent_runs(limit: int = 100, _=Depends(require_role(Role.ADMIN)), db: Session = Depends(get_db)):
    rows = db.query(AgentRun).order_by(AgentRun.created_at.desc()).limit(limit).all()
    return [{
        "id": str(r.id), "agent": r.agent_name, "org_id": str(r.organization_id) if r.organization_id else None,
        "status": r.status, "duration_ms": r.duration_ms, "created_at": r.created_at.isoformat(),
        "error": r.error,
    } for r in rows]


@router.get("/editors")
def editors(_=Depends(require_role(Role.ADMIN)), db: Session = Depends(get_db)):
    rows = db.query(EditorProfile, User).join(User, User.id == EditorProfile.user_id).all()
    return [{
        "user_id": str(u.id), "email": u.email, "specialties": ep.specialties,
        "rating": ep.rating_avg, "jobs_completed": ep.jobs_completed, "active": ep.active,
    } for ep, u in rows]
