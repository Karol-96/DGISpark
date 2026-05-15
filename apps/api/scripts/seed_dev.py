"""Dev seed: one admin, one editor, one client org with a brand profile."""
import uuid
from app.db import SessionLocal
from app.models import User, Organization, Membership, Role, EditorProfile

db = SessionLocal()

admin = User(clerk_user_id="dev_admin", email="admin@contentfactory.local", display_name="Admin")
editor = User(clerk_user_id="dev_editor", email="editor@contentfactory.local", display_name="Editor One")
client = User(clerk_user_id="dev_client", email="client@contentfactory.local", display_name="Client One")
db.add_all([admin, editor, client]); db.commit()

org = Organization(name="Demo Cafe", slug=f"demo-cafe-{uuid.uuid4().hex[:6]}", industry="cafe", city="Sydney", website_url="https://example.com")
db.add(org); db.flush()
db.add_all([
    Membership(user_id=admin.id, organization_id=org.id, role=Role.ADMIN),
    Membership(user_id=client.id, organization_id=org.id, role=Role.CLIENT),
    Membership(user_id=editor.id, organization_id=org.id, role=Role.EDITOR),
])
db.add(EditorProfile(user_id=editor.id, specialties=["reels", "food"], active=True, payout_method="wise"))
db.commit()
print("seeded:", org.name, org.id)
