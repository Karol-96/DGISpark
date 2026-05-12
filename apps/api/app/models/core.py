"""
Core data model. Multi-tenant via organizations; users join orgs via memberships.

Soft delete via deleted_at; created_at/updated_at on every table.
agent_runs is append-only (enforced at DB-role level in migration).
"""
from __future__ import annotations

import enum
import uuid
from datetime import datetime
from typing import Optional

from sqlalchemy import (
    String,
    Text,
    Integer,
    BigInteger,
    Boolean,
    ForeignKey,
    DateTime,
    JSON,
    Enum as SAEnum,
    func,
    Index,
)
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ..db import Base


def uuid_pk() -> Mapped[uuid.UUID]:
    return mapped_column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)


class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
    deleted_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True), nullable=True)


# --- enums ---

class Role(str, enum.Enum):
    CLIENT = "client"
    EDITOR = "editor"
    SHOOTER = "shooter"
    ADMIN = "admin"


class ContentStatus(str, enum.Enum):
    REQUESTED = "requested"
    BRIEFED = "briefed"
    EDITING = "editing"
    QA = "qa"
    AWAITING_APPROVAL = "awaiting_approval"
    APPROVED = "approved"
    SCHEDULED = "scheduled"
    PUBLISHED = "published"
    REVISION = "revision"
    REJECTED = "rejected"


class PlatformKind(str, enum.Enum):
    INSTAGRAM = "instagram"
    FACEBOOK = "facebook"
    TIKTOK = "tiktok"  # scaffolded; not in MVP


# --- core ---

class User(Base, TimestampMixin):
    __tablename__ = "users"
    id: Mapped[uuid.UUID] = uuid_pk()
    clerk_user_id: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    display_name: Mapped[Optional[str]] = mapped_column(String(255))
    avatar_url: Mapped[Optional[str]] = mapped_column(Text)

    memberships: Mapped[list["Membership"]] = relationship(back_populates="user")


class Organization(Base, TimestampMixin):
    __tablename__ = "organizations"
    id: Mapped[uuid.UUID] = uuid_pk()
    name: Mapped[str] = mapped_column(String(255))
    slug: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    industry: Mapped[Optional[str]] = mapped_column(String(120))
    city: Mapped[Optional[str]] = mapped_column(String(120))
    website_url: Mapped[Optional[str]] = mapped_column(Text)
    onboarding_state: Mapped[str] = mapped_column(String(40), default="started")

    memberships: Mapped[list["Membership"]] = relationship(back_populates="organization")
    brand_profile: Mapped[Optional["BrandProfile"]] = relationship(back_populates="organization", uselist=False)


class Membership(Base, TimestampMixin):
    __tablename__ = "memberships"
    id: Mapped[uuid.UUID] = uuid_pk()
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"))
    role: Mapped[Role] = mapped_column(SAEnum(Role, name="role"), default=Role.CLIENT)

    user: Mapped[User] = relationship(back_populates="memberships")
    organization: Mapped[Organization] = relationship(back_populates="memberships")

    __table_args__ = (Index("ix_membership_user_org", "user_id", "organization_id", unique=True),)


class BrandProfile(Base, TimestampMixin):
    __tablename__ = "brand_profiles"
    id: Mapped[uuid.UUID] = uuid_pk()
    organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"), unique=True)

    brand_voice: Mapped[Optional[str]] = mapped_column(Text)
    target_audience: Mapped[Optional[str]] = mapped_column(Text)
    content_pillars: Mapped[Optional[list]] = mapped_column(JSONB)  # ["educational", ...]
    tone_descriptors: Mapped[Optional[list]] = mapped_column(JSONB)
    color_palette: Mapped[Optional[list]] = mapped_column(JSONB)    # ["#aabbcc", ...]
    competitor_hints: Mapped[Optional[list]] = mapped_column(JSONB)
    sample_caption: Mapped[Optional[str]] = mapped_column(Text)

    source_urls: Mapped[Optional[dict]] = mapped_column(JSONB)  # raw scraped sources
    confidence: Mapped[Optional[float]] = mapped_column()
    generated_by_run_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True))

    organization: Mapped[Organization] = relationship(back_populates="brand_profile")


class Plan(Base, TimestampMixin):
    __tablename__ = "plans"
    id: Mapped[uuid.UUID] = uuid_pk()
    code: Mapped[str] = mapped_column(String(40), unique=True)  # starter | growth | pro
    name: Mapped[str] = mapped_column(String(120))
    price_aud_cents: Mapped[int] = mapped_column(Integer)
    reels_per_month: Mapped[int] = mapped_column(Integer, default=0)
    banners_per_month: Mapped[int] = mapped_column(Integer, default=0)
    shoots_per_month: Mapped[int] = mapped_column(Integer, default=0)
    stripe_price_id: Mapped[Optional[str]] = mapped_column(String(120))


class Subscription(Base, TimestampMixin):
    __tablename__ = "subscriptions"
    id: Mapped[uuid.UUID] = uuid_pk()
    organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"), unique=True)
    plan_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("plans.id"))
    stripe_subscription_id: Mapped[Optional[str]] = mapped_column(String(120), index=True)
    stripe_customer_id: Mapped[Optional[str]] = mapped_column(String(120), index=True)
    status: Mapped[str] = mapped_column(String(40), default="incomplete")
    current_period_end: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    auto_publish_unlocked_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))


class PlatformConnection(Base, TimestampMixin):
    __tablename__ = "platform_connections"
    id: Mapped[uuid.UUID] = uuid_pk()
    organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"), index=True)
    platform: Mapped[PlatformKind] = mapped_column(SAEnum(PlatformKind, name="platform_kind"))
    external_account_id: Mapped[str] = mapped_column(String(255))
    display_name: Mapped[Optional[str]] = mapped_column(String(255))
    access_token_encrypted: Mapped[str] = mapped_column(Text)
    refresh_token_encrypted: Mapped[Optional[str]] = mapped_column(Text)
    token_expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    meta: Mapped[Optional[dict]] = mapped_column(JSONB)


class ContentRequest(Base, TimestampMixin):
    __tablename__ = "content_requests"
    id: Mapped[uuid.UUID] = uuid_pk()
    organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"), index=True)
    title: Mapped[str] = mapped_column(String(255))
    objective: Mapped[Optional[str]] = mapped_column(Text)
    target_platforms: Mapped[list] = mapped_column(JSONB, default=list)
    status: Mapped[ContentStatus] = mapped_column(SAEnum(ContentStatus, name="content_status"), default=ContentStatus.REQUESTED)
    assigned_editor_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("users.id"), nullable=True)
    due_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))


class RawAsset(Base, TimestampMixin):
    __tablename__ = "raw_assets"
    id: Mapped[uuid.UUID] = uuid_pk()
    organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"), index=True)
    content_request_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("content_requests.id"))
    s3_key: Mapped[str] = mapped_column(Text)
    mime_type: Mapped[str] = mapped_column(String(120))
    size_bytes: Mapped[int] = mapped_column(BigInteger)
    duration_ms: Mapped[Optional[int]] = mapped_column(Integer)
    width: Mapped[Optional[int]] = mapped_column(Integer)
    height: Mapped[Optional[int]] = mapped_column(Integer)
    thumbnail_s3_key: Mapped[Optional[str]] = mapped_column(Text)
    tags: Mapped[Optional[list]] = mapped_column(JSONB)


class Brief(Base, TimestampMixin):
    __tablename__ = "briefs"
    id: Mapped[uuid.UUID] = uuid_pk()
    content_request_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("content_requests.id"), unique=True)
    hook: Mapped[Optional[str]] = mapped_column(Text)
    structure: Mapped[Optional[str]] = mapped_column(Text)
    cta: Mapped[Optional[str]] = mapped_column(Text)
    target_length_sec: Mapped[Optional[int]] = mapped_column(Integer)
    music_vibe: Mapped[Optional[str]] = mapped_column(String(255))
    reference_urls: Mapped[Optional[list]] = mapped_column(JSONB)
    notes: Mapped[Optional[str]] = mapped_column(Text)
    generated_by_run_id: Mapped[Optional[uuid.UUID]] = mapped_column(UUID(as_uuid=True))


class EditedAsset(Base, TimestampMixin):
    __tablename__ = "edited_assets"
    id: Mapped[uuid.UUID] = uuid_pk()
    content_request_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("content_requests.id"), index=True)
    editor_user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    version: Mapped[int] = mapped_column(Integer, default=1)
    s3_key: Mapped[str] = mapped_column(Text)
    thumbnail_s3_key: Mapped[Optional[str]] = mapped_column(Text)
    qa_status: Mapped[str] = mapped_column(String(40), default="pending")  # pending|passed|failed
    qa_notes: Mapped[Optional[dict]] = mapped_column(JSONB)
    captions: Mapped[Optional[list]] = mapped_column(JSONB)  # variants


class Approval(Base, TimestampMixin):
    __tablename__ = "approvals"
    id: Mapped[uuid.UUID] = uuid_pk()
    edited_asset_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("edited_assets.id"), index=True)
    approver_user_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("users.id"))
    decision: Mapped[Optional[str]] = mapped_column(String(40))  # approve|revise|reject
    comment: Mapped[Optional[str]] = mapped_column(Text)
    revision_count: Mapped[int] = mapped_column(Integer, default=0)


class ScheduledPost(Base, TimestampMixin):
    __tablename__ = "scheduled_posts"
    id: Mapped[uuid.UUID] = uuid_pk()
    organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"), index=True)
    edited_asset_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("edited_assets.id"))
    platform: Mapped[PlatformKind] = mapped_column(SAEnum(PlatformKind, name="platform_kind"))
    caption: Mapped[Optional[str]] = mapped_column(Text)
    scheduled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), index=True)
    status: Mapped[str] = mapped_column(String(40), default="scheduled")  # scheduled|publishing|published|failed
    posted_external_id: Mapped[Optional[str]] = mapped_column(String(255))
    error: Mapped[Optional[str]] = mapped_column(Text)


class PublishEvent(Base, TimestampMixin):
    __tablename__ = "publish_events"
    id: Mapped[uuid.UUID] = uuid_pk()
    scheduled_post_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("scheduled_posts.id"), index=True)
    platform: Mapped[PlatformKind] = mapped_column(SAEnum(PlatformKind, name="platform_kind"))
    event_type: Mapped[str] = mapped_column(String(80))  # publish_attempted|publish_succeeded|publish_failed
    payload: Mapped[Optional[dict]] = mapped_column(JSONB)


class AgentRun(Base):
    """Append-only audit log of every agent action. Migration revokes UPDATE/DELETE from app role."""
    __tablename__ = "agent_runs"
    id: Mapped[uuid.UUID] = uuid_pk()
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    organization_id: Mapped[Optional[uuid.UUID]] = mapped_column(ForeignKey("organizations.id"), index=True, nullable=True)
    agent_name: Mapped[str] = mapped_column(String(120), index=True)
    actor: Mapped[Optional[str]] = mapped_column(String(120))  # user id or "system"
    model: Mapped[Optional[str]] = mapped_column(String(120))
    inputs_hash: Mapped[Optional[str]] = mapped_column(String(64))
    inputs: Mapped[Optional[dict]] = mapped_column(JSONB)
    outputs: Mapped[Optional[dict]] = mapped_column(JSONB)
    status: Mapped[str] = mapped_column(String(40), default="ok")
    duration_ms: Mapped[Optional[int]] = mapped_column(Integer)
    error: Mapped[Optional[str]] = mapped_column(Text)


class Notification(Base, TimestampMixin):
    __tablename__ = "notifications"
    id: Mapped[uuid.UUID] = uuid_pk()
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), index=True)
    kind: Mapped[str] = mapped_column(String(80))
    title: Mapped[str] = mapped_column(String(255))
    body: Mapped[Optional[str]] = mapped_column(Text)
    href: Mapped[Optional[str]] = mapped_column(Text)
    read_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))


class EditorProfile(Base, TimestampMixin):
    __tablename__ = "editor_profiles"
    id: Mapped[uuid.UUID] = uuid_pk()
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), unique=True)
    specialties: Mapped[Optional[list]] = mapped_column(JSONB)
    portfolio_urls: Mapped[Optional[list]] = mapped_column(JSONB)
    rating_avg: Mapped[float] = mapped_column(default=0.0)
    jobs_completed: Mapped[int] = mapped_column(Integer, default=0)
    payout_method: Mapped[Optional[str]] = mapped_column(String(40))  # wise|payoneer
    payout_details_encrypted: Mapped[Optional[str]] = mapped_column(Text)
    active: Mapped[bool] = mapped_column(Boolean, default=True)


class ShooterProfile(Base, TimestampMixin):
    __tablename__ = "shooter_profiles"
    id: Mapped[uuid.UUID] = uuid_pk()
    user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"), unique=True)
    city: Mapped[str] = mapped_column(String(120))
    radius_km: Mapped[int] = mapped_column(Integer, default=25)
    day_rate_aud_cents: Mapped[int] = mapped_column(Integer)
    specialties: Mapped[Optional[list]] = mapped_column(JSONB)
    portfolio_urls: Mapped[Optional[list]] = mapped_column(JSONB)
    abn: Mapped[Optional[str]] = mapped_column(String(40))
    gst_registered: Mapped[bool] = mapped_column(Boolean, default=False)
    insurance_doc_s3_key: Mapped[Optional[str]] = mapped_column(Text)
    insurance_expires_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    rating_avg: Mapped[float] = mapped_column(default=0.0)
    active: Mapped[bool] = mapped_column(Boolean, default=False)


class Booking(Base, TimestampMixin):
    __tablename__ = "bookings"
    id: Mapped[uuid.UUID] = uuid_pk()
    organization_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("organizations.id"))
    shooter_user_id: Mapped[uuid.UUID] = mapped_column(ForeignKey("users.id"))
    scope: Mapped[Optional[str]] = mapped_column(Text)
    scheduled_at: Mapped[datetime] = mapped_column(DateTime(timezone=True))
    duration_hours: Mapped[int] = mapped_column(Integer, default=2)
    rate_aud_cents: Mapped[int] = mapped_column(Integer)
    deposit_aud_cents: Mapped[int] = mapped_column(Integer)
    status: Mapped[str] = mapped_column(String(40), default="pending")
    stripe_payment_intent_id: Mapped[Optional[str]] = mapped_column(String(120))
