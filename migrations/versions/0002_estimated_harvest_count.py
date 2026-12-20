"""Add estimated harvest counts to field crops.

Revision ID: 0002_estimated_harvest_count
Revises: 0001_initial_schema
Create Date: 2026-12-20
"""
from alembic import op
import sqlalchemy as sa


revision = "0002_estimated_harvest_count"
down_revision = "0001_initial_schema"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column(
        "field_crops",
        sa.Column("estimated_harvest_count", sa.Integer(), nullable=True),
    )
    op.create_check_constraint(
        "ck_field_crops_estimated_harvest_count_nonnegative",
        "field_crops",
        "estimated_harvest_count IS NULL OR estimated_harvest_count >= 0",
    )


def downgrade() -> None:
    op.drop_constraint(
        "ck_field_crops_estimated_harvest_count_nonnegative",
        "field_crops",
        type_="check",
    )
    op.drop_column("field_crops", "estimated_harvest_count")