"""Stripe checkout + webhook for subscriptions."""
from datetime import datetime, timezone, timedelta
from fastapi import APIRouter, Depends, HTTPException, Request
from sqlalchemy.orm import Session
import stripe

from ..config import get_settings
from ..db import get_db
from ..models import Plan, Subscription, Organization
from ..schemas.dto import PlanOut, CheckoutIn
from ..services.auth import current_user, org_for_user

settings = get_settings()
stripe.api_key = settings.stripe_secret_key
router = APIRouter(prefix="/api/billing", tags=["billing"])


@router.get("/plans", response_model=list[PlanOut])
def plans(db: Session = Depends(get_db)):
    rows = db.query(Plan).filter(Plan.code.in_(["starter", "growth"])).all()
    return rows


@router.post("/checkout")
def checkout(body: CheckoutIn, user=Depends(current_user), db: Session = Depends(get_db)):
    org = org_for_user(db, user)
    plan = db.query(Plan).filter_by(code=body.plan_code).one_or_none()
    if not plan:
        raise HTTPException(404, "plan not found")

    price_id = {
        "starter": settings.stripe_price_starter,
        "growth": settings.stripe_price_growth,
    }.get(body.plan_code)
    if not price_id:
        raise HTTPException(500, "stripe price id not configured")

    session = stripe.checkout.Session.create(
        mode="subscription",
        line_items=[{"price": price_id, "quantity": 1}],
        success_url=f"{settings.app_url}/onboarding/connect?session_id={{CHECKOUT_SESSION_ID}}",
        cancel_url=f"{settings.app_url}/onboarding/plan",
        customer_email=user.email,
        client_reference_id=str(org.id),
        metadata={"organization_id": str(org.id), "plan_code": body.plan_code},
    )
    return {"url": session.url}


@router.post("/webhook")
async def webhook(request: Request, db: Session = Depends(get_db)):
    payload = await request.body()
    sig = request.headers.get("stripe-signature", "")
    try:
        event = stripe.Webhook.construct_event(payload, sig, settings.stripe_webhook_secret)
    except Exception as e:
        raise HTTPException(400, f"bad signature: {e}")

    if event["type"] in ("checkout.session.completed", "customer.subscription.updated", "customer.subscription.created"):
        obj = event["data"]["object"]
        org_id = obj.get("client_reference_id") or obj.get("metadata", {}).get("organization_id")
        if not org_id:
            return {"ignored": True}
        org = db.get(Organization, org_id)
        if not org:
            return {"ignored": True}
        plan_code = obj.get("metadata", {}).get("plan_code", "starter")
        plan = db.query(Plan).filter_by(code=plan_code).one_or_none()
        sub = db.query(Subscription).filter_by(organization_id=org.id).one_or_none()
        if not sub:
            sub = Subscription(organization_id=org.id, plan_id=plan.id if plan else None)
            db.add(sub)
        sub.stripe_subscription_id = obj.get("subscription") or obj.get("id")
        sub.stripe_customer_id = obj.get("customer")
        sub.status = obj.get("status", "active")
        sub.auto_publish_unlocked_at = datetime.now(timezone.utc) + timedelta(days=90)
        if org.onboarding_state == "plan_select":
            org.onboarding_state = "connect_platforms"
        db.commit()
    return {"ok": True}
