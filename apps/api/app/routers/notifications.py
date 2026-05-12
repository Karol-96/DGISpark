"""In-app SSE notifications + list/read endpoints."""
import asyncio
import json
from datetime import datetime
from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session

from ..db import get_db, SessionLocal
from ..models import Notification
from ..services.auth import current_user

router = APIRouter(prefix="/api/notifications", tags=["notifications"])


@router.get("")
def list_notifications(user=Depends(current_user), db: Session = Depends(get_db)):
    rows = db.query(Notification).filter_by(user_id=user.id).order_by(Notification.created_at.desc()).limit(50).all()
    return [{
        "id": str(n.id), "kind": n.kind, "title": n.title, "body": n.body, "href": n.href,
        "read": bool(n.read_at), "created_at": n.created_at.isoformat(),
    } for n in rows]


@router.post("/read-all")
def read_all(user=Depends(current_user), db: Session = Depends(get_db)):
    db.query(Notification).filter_by(user_id=user.id, read_at=None).update({"read_at": datetime.utcnow()})
    db.commit()
    return {"ok": True}


@router.get("/stream")
async def stream(user=Depends(current_user)):
    async def gen():
        last_id = None
        while True:
            db = SessionLocal()
            try:
                q = db.query(Notification).filter_by(user_id=user.id).order_by(Notification.created_at.desc()).limit(10)
                rows = q.all()
                if rows and rows[0].id != last_id:
                    last_id = rows[0].id
                    yield f"data: {json.dumps([{'id': str(r.id), 'title': r.title, 'href': r.href} for r in rows])}\n\n"
            finally:
                db.close()
            await asyncio.sleep(5)
    return StreamingResponse(gen(), media_type="text/event-stream")
