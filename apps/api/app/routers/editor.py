"""Editor (Nepal) endpoints — job queue, submit edits."""
import uuid
from fastapi import APIRouter, Depends, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session
from pydantic import BaseModel

from ..db import get_db, SessionLocal
from ..models import ContentRequest, ContentStatus, EditedAsset, Brief, Role
from ..services.auth import current_user, require_role
from ..services.storage import presigned_get, presigned_put
from ..agents import qa_validator

router = APIRouter(prefix="/api/editor", tags=["editor"])


@router.get("/queue")
def queue(user=Depends(require_role(Role.EDITOR)), db: Session = Depends(get_db)):
    rows = db.query(ContentRequest).filter(
        ContentRequest.status.in_([ContentStatus.BRIEFED, ContentStatus.EDITING, ContentStatus.REVISION])
    ).filter(
        (ContentRequest.assigned_editor_id == user.id) | (ContentRequest.assigned_editor_id.is_(None))
    ).order_by(ContentRequest.due_at.asc().nullslast()).limit(50).all()
    return [{"id": str(r.id), "title": r.title, "status": r.status.value, "due_at": r.due_at.isoformat() if r.due_at else None} for r in rows]


@router.post("/jobs/{req_id}/claim")
def claim(req_id: uuid.UUID, user=Depends(require_role(Role.EDITOR)), db: Session = Depends(get_db)):
    req = db.get(ContentRequest, req_id)
    if not req:
        raise HTTPException(404, "not found")
    if req.assigned_editor_id and req.assigned_editor_id != user.id:
        raise HTTPException(409, "already claimed")
    req.assigned_editor_id = user.id
    req.status = ContentStatus.EDITING
    db.commit()
    return {"ok": True}


@router.get("/jobs/{req_id}")
def job_detail(req_id: uuid.UUID, user=Depends(require_role(Role.EDITOR)), db: Session = Depends(get_db)):
    req = db.get(ContentRequest, req_id)
    if not req:
        raise HTTPException(404, "not found")
    brief = db.query(Brief).filter_by(content_request_id=req.id).one_or_none()
    from ..models import RawAsset
    raws = db.query(RawAsset).filter_by(content_request_id=req.id).all()
    return {
        "id": str(req.id),
        "title": req.title,
        "objective": req.objective,
        "brief": {
            "hook": brief.hook if brief else None,
            "structure": brief.structure if brief else None,
            "cta": brief.cta if brief else None,
            "target_length_sec": brief.target_length_sec if brief else None,
            "music_vibe": brief.music_vibe if brief else None,
        } if brief else None,
        "raw_assets": [{"id": str(r.id), "url": presigned_get(r.s3_key), "mime": r.mime_type} for r in raws],
    }


class SubmitEditIn(BaseModel):
    filename: str
    content_type: str = "video/mp4"


@router.post("/jobs/{req_id}/submit-init")
def submit_init(req_id: uuid.UUID, body: SubmitEditIn, user=Depends(require_role(Role.EDITOR)), db: Session = Depends(get_db)):
    req = db.get(ContentRequest, req_id)
    if not req:
        raise HTTPException(404, "not found")
    asset_id = uuid.uuid4()
    key = f"orgs/{req.organization_id}/edited/{asset_id}/{body.filename}"
    asset = EditedAsset(id=asset_id, content_request_id=req.id, editor_user_id=user.id, s3_key=key, version=1)
    db.add(asset)
    db.commit()
    return {"asset_id": str(asset_id), "upload_url": presigned_put(key, body.content_type)}


class SubmitFinalizeIn(BaseModel):
    asset_id: uuid.UUID


@router.post("/jobs/{req_id}/submit")
def submit(req_id: uuid.UUID, body: SubmitFinalizeIn, background: BackgroundTasks, user=Depends(require_role(Role.EDITOR)), db: Session = Depends(get_db)):
    req = db.get(ContentRequest, req_id)
    asset = db.get(EditedAsset, body.asset_id)
    if not req or not asset:
        raise HTTPException(404, "not found")
    req.status = ContentStatus.QA
    db.commit()
    background.add_task(_qa_async, asset.id)
    return {"ok": True}


def _qa_async(asset_id: uuid.UUID):
    db = SessionLocal()
    try:
        qa_validator.run(db, asset_id)
        asset = db.get(EditedAsset, asset_id)
        req = db.get(ContentRequest, asset.content_request_id)
        if asset.qa_status == "passed":
            req.status = ContentStatus.AWAITING_APPROVAL
        else:
            req.status = ContentStatus.EDITING  # back to editor
        db.commit()
    finally:
        db.close()
