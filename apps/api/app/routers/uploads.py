"""Presigned upload init for raw assets."""
import uuid
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import RawAsset
from ..schemas.dto import UploadInitIn, UploadInitOut
from ..services.auth import current_user, org_for_user
from ..services.storage import presigned_put

router = APIRouter(prefix="/api/uploads", tags=["uploads"])


@router.post("/init", response_model=UploadInitOut)
def init_upload(body: UploadInitIn, user=Depends(current_user), db: Session = Depends(get_db)):
    org = org_for_user(db, user)
    asset_id = uuid.uuid4()
    safe = body.filename.replace(" ", "_")
    key = f"orgs/{org.id}/raw/{asset_id}/{safe}"
    asset = RawAsset(
        id=asset_id,
        organization_id=org.id,
        content_request_id=body.content_request_id,
        s3_key=key,
        mime_type=body.content_type,
        size_bytes=body.size_bytes,
    )
    db.add(asset)
    db.commit()
    return UploadInitOut(asset_id=asset_id, upload_url=presigned_put(key, body.content_type), s3_key=key)
