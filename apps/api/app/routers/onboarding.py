"""Onboarding endpoints — signup → brand profile generation → reveal."""
import re
import uuid
from fastapi import APIRouter, Depends, BackgroundTasks, HTTPException
from sqlalchemy.orm import Session

from ..db import get_db
from ..models import Organization, Membership, BrandProfile, Role
from ..schemas.dto import OnboardingStartIn, OrganizationOut, BrandProfileOut, BrandProfilePatch
from ..services.auth import current_user, org_for_user
from ..agents import brand_profiler

router = APIRouter(prefix="/api/onboarding", tags=["onboarding"])


def _slugify(s: str) -> str:
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-") + "-" + uuid.uuid4().hex[:6]


@router.post("/start", response_model=OrganizationOut)
async def start(
    body: OnboardingStartIn,
    background: BackgroundTasks,
    user=Depends(current_user),
    db: Session = Depends(get_db),
):
    org = Organization(
        name=body.business_name,
        slug=_slugify(body.business_name),
        industry=body.industry,
        city=body.city,
        website_url=body.website_url,
        onboarding_state="profiling",
    )
    db.add(org)
    db.flush()
    db.add(Membership(user_id=user.id, organization_id=org.id, role=Role.CLIENT))
    db.commit()
    db.refresh(org)

    background.add_task(_run_profiler, org.id)
    return org


async def _run_profiler(org_id: uuid.UUID):
    from ..db import SessionLocal
    db = SessionLocal()
    try:
        await brand_profiler.run(db, org_id)
    except Exception as e:
        org = db.get(Organization, org_id)
        if org:
            org.onboarding_state = f"profile_error:{str(e)[:120]}"
            db.commit()
    finally:
        db.close()


@router.get("/me", response_model=OrganizationOut)
def me(user=Depends(current_user), db: Session = Depends(get_db)):
    return org_for_user(db, user)


@router.get("/brand-profile", response_model=BrandProfileOut | None)
def get_brand_profile(user=Depends(current_user), db: Session = Depends(get_db)):
    org = org_for_user(db, user)
    return db.query(BrandProfile).filter_by(organization_id=org.id).one_or_none()


@router.patch("/brand-profile", response_model=BrandProfileOut)
def patch_brand_profile(
    body: BrandProfilePatch,
    user=Depends(current_user),
    db: Session = Depends(get_db),
):
    org = org_for_user(db, user)
    profile = db.query(BrandProfile).filter_by(organization_id=org.id).one_or_none()
    if not profile:
        raise HTTPException(404, "brand profile not ready yet")
    for k, v in body.model_dump(exclude_unset=True).items():
        setattr(profile, k, v)
    db.commit()
    db.refresh(profile)
    return profile


@router.post("/confirm-brand")
def confirm_brand(user=Depends(current_user), db: Session = Depends(get_db)):
    org = org_for_user(db, user)
    org.onboarding_state = "plan_select"
    db.commit()
    return {"ok": True, "next": "plan_select"}
