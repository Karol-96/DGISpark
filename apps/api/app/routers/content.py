"""Content requests, briefs, scheduling, approvals."""
import uuid
from datetime import datetime
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel

from ..db import get_db, SessionLocal
from ..models import ContentRequest, ContentStatus, EditedAsset, Approval, ScheduledPost, PlatformKind, Subscription
from ..schemas.dto import ContentRequestIn
from ..services.auth import current_user, org_for_user
from ..agents import brief_generator, qa_validator, caption_writer

router = APIRouter(prefix="/api/content", tags=["content"])


@router.post("/requests")
async def create_request(body: ContentRequestIn, background: BackgroundTasks, user=Depends(current_user), db: Session = Depends(get_db)):
    org = org_for_user(db, user)
    req = ContentRequest(
        organization_id=org.id,
        title=body.title,
        objective=body.objective,
        target_platforms=body.target_platforms,
        status=ContentStatus.REQUESTED,
    )
    db.add(req)
    db.commit()
    db.refresh(req)
    background.add_task(_brief_async, req.id)
    return {"id": str(req.id), "status": req.status.value}


async def _brief_async(req_id: uuid.UUID):
    db = SessionLocal()
    try:
        await brief_generator.run(db, req_id)
    finally:
        db.close()


@router.get("/requests")
def list_requests(user=Depends(current_user), db: Session = Depends(get_db)):
    org = org_for_user(db, user)
    rows = db.query(ContentRequest).filter_by(organization_id=org.id).order_by(ContentRequest.created_at.desc()).limit(100).all()
    return [{"id": str(r.id), "title": r.title, "status": r.status.value, "created_at": r.created_at.isoformat()} for r in rows]


class ApprovalDecision(BaseModel):
    decision: str  # approve | revise | reject
    comment: str | None = None


@router.post("/edited/{asset_id}/decision")
async def decide(asset_id: uuid.UUID, body: ApprovalDecision, background: BackgroundTasks, user=Depends(current_user), db: Session = Depends(get_db)):
    asset = db.get(EditedAsset, asset_id)
    if not asset:
        raise HTTPException(404, "not found")
    appr = Approval(edited_asset_id=asset.id, approver_user_id=user.id, decision=body.decision, comment=body.comment)
    db.add(appr)

    if body.decision == "approve":
        req = db.get(ContentRequest, asset.content_request_id)
        req.status = ContentStatus.APPROVED
        background.add_task(_captions_async, asset.id)
    elif body.decision == "revise":
        req = db.get(ContentRequest, asset.content_request_id)
        req.status = ContentStatus.REVISION
    elif body.decision == "reject":
        req = db.get(ContentRequest, asset.content_request_id)
        req.status = ContentStatus.REJECTED
    db.commit()
    return {"ok": True}


async def _captions_async(asset_id: uuid.UUID):
    db = SessionLocal()
    try:
        await caption_writer.run(db, asset_id)
    finally:
        db.close()


class ScheduleIn(BaseModel):
    edited_asset_id: uuid.UUID
    platform: PlatformKind
    scheduled_at: datetime
    caption: str


@router.post("/schedule")
def schedule(body: ScheduleIn, user=Depends(current_user), db: Session = Depends(get_db)):
    org = org_for_user(db, user)
    sub = db.query(Subscription).filter_by(organization_id=org.id).one_or_none()
    if not sub or sub.status not in ("active", "trialing"):
        raise HTTPException(402, "no active subscription")

    sp = ScheduledPost(
        organization_id=org.id,
        edited_asset_id=body.edited_asset_id,
        platform=body.platform,
        caption=body.caption,
        scheduled_at=body.scheduled_at,
        status="scheduled",
    )
    db.add(sp)
    req = db.query(ContentRequest).join(EditedAsset, EditedAsset.content_request_id == ContentRequest.id).filter(EditedAsset.id == body.edited_asset_id).first()
    if req:
        req.status = ContentStatus.SCHEDULED
    db.commit()
    return {"id": str(sp.id)}
