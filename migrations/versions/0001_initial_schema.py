"""Create the initial CropSphere schema.

Revision ID: 0001_initial_schema
Revises:
Create Date: 2026-12-20
"""
from datetime import datetime, timezone
from uuid import UUID

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

from geoalchemy2 import Geometry


revision = "0001_initial_schema"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS postgis")

    user_status = postgresql.ENUM(
        "active",
        "inactive",
        name="user_status",
        create_type=False,
    )
    crop_status = postgresql.ENUM(
        "active",
        "inactive",
        name="crop_status",
        create_type=False,
    )
    field_crop_status = postgresql.ENUM(
        "planted",
        "growing",
        "harvested",
        "failed",
        name="field_crop_status",
        create_type=False,
    )
    user_status.create(op.get_bind(), checkfirst=True)
    crop_status.create(op.get_bind(), checkfirst=True)
    field_crop_status.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("first_name", sa.String(length=50), nullable=False),
        sa.Column("middle_name", sa.String(length=50), nullable=True),
        sa.Column("last_name", sa.String(length=50), nullable=False),
        sa.Column("email", sa.String(length=100), nullable=False),
        sa.Column("password_hash", sa.Text(), nullable=False),
        sa.Column("is_active", user_status, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("email"),
    )
    op.create_table(
        "roles",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("name", sa.String(length=50), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("name"),
    )
    op.create_table(
        "farms",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("owner_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("farm_name", sa.String(length=100), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("address", sa.String(length=200), nullable=True),
        sa.Column("municipality", sa.String(length=100), nullable=True),
        sa.Column("province", sa.String(length=100), nullable=True),
        sa.Column("total_area_ha", sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column(
            "boundary",
            Geometry(geometry_type="MULTIPOLYGON", srid=4326, spatial_index=False),
            nullable=True,
        ),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["owner_id"], ["users.id"], name="fk_farms_owner_id_users"),
        sa.UniqueConstraint("farm_name"),
    )
    op.create_index(
        "idx_farms_boundary",
        "farms",
        ["boundary"],
        unique=False,
        postgresql_using="gist",
    )
    op.create_table(
        "fields",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("farm_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("field_name", sa.String(length=100), nullable=False),
        sa.Column("area_ha", sa.Numeric(precision=10, scale=2), nullable=True),
        sa.Column(
            "boundary",
            Geometry(geometry_type="POLYGON", srid=4326, spatial_index=False),
            nullable=True,
        ),
        sa.Column("elevation_m", sa.Numeric(precision=8, scale=2), nullable=True),
        sa.Column("slope_degree", sa.Numeric(precision=6, scale=2), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.ForeignKeyConstraint(["farm_id"], ["farms.id"], name="fk_fields_farm_id_farms"),
        sa.UniqueConstraint("field_name"),
    )
    op.create_index(
        "idx_fields_boundary",
        "fields",
        ["boundary"],
        unique=False,
        postgresql_using="gist",
    )
    op.create_table(
        "crop_types",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("crop_code", sa.String(length=50), nullable=False),
        sa.Column("common_name", sa.String(length=100), nullable=False),
        sa.Column("scientific_name", sa.String(length=100), nullable=True),
        sa.Column("crop_family", sa.String(length=100), nullable=True),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("is_active", crop_status, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("crop_code"),
    )
    op.create_table(
        "user_roles",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("user_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("role_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"], name="fk_user_roles_user_id_users", ondelete="CASCADE"),
        sa.ForeignKeyConstraint(["role_id"], ["roles.id"], name="fk_user_roles_role_id_roles", ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("user_id", "role_id", name="uq_user_roles_user_role"),
    )
    op.create_table(
        "field_crops",
        sa.Column("id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("field_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("crop_type_id", sa.Uuid(as_uuid=True), nullable=False),
        sa.Column("planting_date", sa.DateTime(timezone=True), nullable=False),
        sa.Column("expected_harvest_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("actual_harvest_date", sa.DateTime(timezone=True), nullable=True),
        sa.Column("planting_method", sa.String(length=50), nullable=True),
        sa.Column("status", field_crop_status, nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=True),
        sa.ForeignKeyConstraint(["field_id"], ["fields.id"], name="fk_field_crops_field_id_fields"),
        sa.ForeignKeyConstraint(["crop_type_id"], ["crop_types.id"], name="fk_field_crops_crop_type_id_crop_types"),
        sa.PrimaryKeyConstraint("id"),
    )

    roles_table = sa.table(
        "roles",
        sa.column("id", sa.Uuid(as_uuid=True)),
        sa.column("name", sa.String(length=50)),
        sa.column("description", sa.Text()),
        sa.column("created_at", sa.DateTime(timezone=True)),
        sa.column("updated_at", sa.DateTime(timezone=True)),
    )
    now = datetime.now(timezone.utc)
    op.bulk_insert(
        roles_table,
        [
            {"id": UUID("00000000-0000-4000-8000-000000000001"), "name": "admin", "description": "System administrator", "created_at": now, "updated_at": now},
            {"id": UUID("00000000-0000-4000-8000-000000000002"), "name": "researcher", "description": "Research user", "created_at": now, "updated_at": now},
            {"id": UUID("00000000-0000-4000-8000-000000000003"), "name": "farmer", "description": "Farm owner", "created_at": now, "updated_at": now},
            {"id": UUID("00000000-0000-4000-8000-000000000004"), "name": "analyst", "description": "Read-only analyst", "created_at": now, "updated_at": now},
        ],
    )


def downgrade() -> None:
    op.drop_table("field_crops")
    op.drop_table("user_roles")
    op.drop_table("crop_types")
    op.drop_index("idx_fields_boundary", table_name="fields")
    op.drop_table("fields")
    op.drop_index("idx_farms_boundary", table_name="farms")
    op.drop_table("farms")
    op.drop_table("roles")
    op.drop_table("users")
    op.execute("DROP TYPE field_crop_status")
    op.execute("DROP TYPE crop_status")
    op.execute("DROP TYPE user_status")