"""Celery app + beat schedule for publishing + analytics."""
import asyncio
import uuid
from datetime import datetime, timezone
from celery import Celery
from celery.schedules import crontab

from .config import get_settings
from .db import SessionLocal
from .models import ScheduledPost, EditedAsset, PlatformKind, PlatformConnection, PublishEvent, Subscription
from .services.storage import presigned_get
from .services.crypto import decrypt
from .services import meta_publisher

settings = get_settings()
celery_app = Celery("contentfactory", broker=settings.redis_url, backend=settings.redis_url)
celery_app.conf.timezone = "Australia/Sydney"

celery_app.conf.beat_schedule = {
    "publish-due-posts": {"task": "app.worker.publish_due_posts", "schedule": 60.0},
    "pull-analytics-nightly": {"task": "app.worker.pull_analytics", "schedule": crontab(hour=3, minute=30)},
}


@celery_app.task
def publish_due_posts():
    db = SessionLocal()
    now = datetime.now(timezone.utc)
    try:
        due = db.query(ScheduledPost).filter(
            ScheduledPost.status == "scheduled",
            ScheduledPost.scheduled_at <= now,
        ).limit(20).all()
        for sp in due:
            try:
                _publish_one(db, sp)
            except Exception as e:
                sp.status = "failed"
                sp.error = repr(e)[:1000]
                db.add(PublishEvent(scheduled_post_id=sp.id, platform=sp.platform, event_type="publish_failed", payload={"error": repr(e)[:500]}))
                db.commit()
    finally:
        db.close()


def _publish_one(db, sp: ScheduledPost):
    # Hard gate: never auto-publish during 90d trust window
    sub = db.query(Subscription).filter_by(organization_id=sp.organization_id).one_or_none()
    if not sub or not sub.auto_publish_unlocked_at or sub.auto_publish_unlocked_at > datetime.now(timezone.utc):
        # require explicit manual confirm via approvals flow; mark held
        return
    sp.status = "publishing"
    db.commit()
    db.add(PublishEvent(scheduled_post_id=sp.id, platform=sp.platform, event_type="publish_attempted", payload={}))

    asset = db.get(EditedAsset, sp.edited_asset_id)
    conn = db.query(PlatformConnection).filter_by(organization_id=sp.organization_id, platform=sp.platform).first()
    if not asset or not conn:
        raise RuntimeError("missing asset or platform connection")

    video_url = presigned_get(asset.s3_key, expires_in=86400)
    token = decrypt(conn.access_token_encrypted)
    external_id = None
    if sp.platform == PlatformKind.INSTAGRAM:
        ig_user_id = conn.meta.get("ig_user_id")
        external_id = asyncio.run(meta_publisher.publish_instagram_reel(ig_user_id, token, video_url, sp.caption or ""))
    elif sp.platform == PlatformKind.FACEBOOK:
        page_id = conn.meta.get("page_id")
        external_id = asyncio.run(meta_publisher.publish_facebook_video(page_id, token, video_url, sp.caption or ""))
    sp.posted_external_id = external_id
    sp.status = "published"
    db.add(PublishEvent(scheduled_post_id=sp.id, platform=sp.platform, event_type="publish_succeeded", payload={"external_id": external_id}))
    db.commit()


@celery_app.task
def pull_analytics():
    # nightly insights pull stub — implementation in v1.1
    pass
