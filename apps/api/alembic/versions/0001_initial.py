"""initial schema

Revision ID: 0001
Revises:
Create Date: 2026-05-12

Note: run `alembic revision --autogenerate -m "tweaks"` after edits.
This bootstrap migration uses metadata create_all to keep things simple for v0.
"""
from alembic import op
import sqlalchemy as sa
from app.db import Base
from app import models  # noqa: F401

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    bind = op.get_bind()
    Base.metadata.create_all(bind=bind)

    # agent_runs append-only: revoke UPDATE/DELETE from app role.
    # In production, create a dedicated app role; here we no-op if role missing.
    op.execute(
        """
        DO $$
        BEGIN
          IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'contentfactory_app') THEN
            REVOKE UPDATE, DELETE ON agent_runs FROM contentfactory_app;
          END IF;
        END $$;
        """
    )

    # seed plans
    op.execute(
        """
        INSERT INTO plans (id, code, name, price_aud_cents, reels_per_month, banners_per_month, shoots_per_month, created_at, updated_at)
        VALUES
          (gen_random_uuid(), 'starter', 'Starter', 39900, 8, 0, 0, now(), now()),
          (gen_random_uuid(), 'growth',  'Growth',  79900, 16, 4, 0, now(), now()),
          (gen_random_uuid(), 'pro',     'Pro',    149900, 24, 8, 1, now(), now())
        ON CONFLICT (code) DO NOTHING;
        """
    )


def downgrade() -> None:
    Base.metadata.drop_all(bind=op.get_bind())
