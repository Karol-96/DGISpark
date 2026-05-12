from datetime import datetime
from typing import Optional
from uuid import UUID
from pydantic import BaseModel, ConfigDict


class OnboardingStartIn(BaseModel):
    business_name: str
    website_url: Optional[str] = None
    industry: Optional[str] = None
    city: Optional[str] = None


class OrganizationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    name: str
    slug: str
    industry: Optional[str] = None
    city: Optional[str] = None
    website_url: Optional[str] = None
    onboarding_state: str


class BrandProfileOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    organization_id: UUID
    brand_voice: Optional[str] = None
    target_audience: Optional[str] = None
    content_pillars: Optional[list] = None
    tone_descriptors: Optional[list] = None
    color_palette: Optional[list] = None
    competitor_hints: Optional[list] = None
    sample_caption: Optional[str] = None
    confidence: Optional[float] = None
    updated_at: datetime


class BrandProfilePatch(BaseModel):
    brand_voice: Optional[str] = None
    target_audience: Optional[str] = None
    content_pillars: Optional[list] = None
    tone_descriptors: Optional[list] = None
    color_palette: Optional[list] = None
    sample_caption: Optional[str] = None


class PlanOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    code: str
    name: str
    price_aud_cents: int
    reels_per_month: int
    banners_per_month: int
    shoots_per_month: int


class CheckoutIn(BaseModel):
    plan_code: str  # starter | growth


class ContentRequestIn(BaseModel):
    title: str
    objective: Optional[str] = None
    target_platforms: list[str] = ["instagram"]


class UploadInitIn(BaseModel):
    filename: str
    content_type: str
    size_bytes: int
    content_request_id: Optional[UUID] = None


class UploadInitOut(BaseModel):
    asset_id: UUID
    upload_url: str
    s3_key: str
