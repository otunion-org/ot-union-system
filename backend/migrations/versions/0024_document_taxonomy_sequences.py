"""Add tenant-scoped document taxonomy and registration sequence buckets.

Revision ID: 0024_document_taxonomy_sequences
Revises: 0023_mailbox_permission_vocabulary
"""
from alembic import op
import sqlalchemy as sa
import uuid
from datetime import datetime, timezone

revision = "0024_document_taxonomy_sequences"
down_revision = "0023_mailbox_permission_vocabulary"
branch_labels = None
depends_on = None

CATEGORIES = [
    ("GOV", "Удирдлага, засаглал", "Дүрэм, хурлын шийдвэр, тогтоол, эрх олголт, сонгууль", "internal"),
    ("COR", "Албан харилцаа", "Ирсэн, явуулсан албан бичиг, хүсэлт, мэдэгдэл, хариу", "internal"),
    ("CBA", "Хамтын гэрээ, хөдөлмөрийн харилцаа", "Хамтын гэрээ, нэмэлт, хэрэгжилт, санал шаардлага, хэлэлцээр", "restricted"),
    ("MTG", "Хурал, зөвлөгөөн", "Хурал, ирц, тэмдэглэл, үүрэг даалгавар", "internal"),
    ("LEG", "Хууль, эрх зүй, маргаан", "Хууль зүйн дүгнэлт, гомдол, нэхэмжлэл, шүүх, өмгөөлөл", "restricted"),
    ("HSE", "ХАБЭА, үйлдвэрлэлийн осол", "Осол, шалгалт, эрсдэлийн үнэлгээ, залруулах арга хэмжээ", "restricted"),
    ("FIN", "Санхүү", "Төсөв, тайлан, гүйлгээ, аудит, төлбөрийн баримт", "restricted"),
    ("MEM", "Гишүүдийн хүсэлт, үйлчилгээ", "Өргөдөл, санал, тусламж, гишүүний үйлчилгээ", "restricted"),
    ("EVD", "Нотлох баримт, эх материал", "Эх имэйл, хавсралт, зураг, бичлэг, баталгаажуулсан хуулбар", "restricted"),
    ("MED", "Мэдээлэл, хэвлэл", "Мэдээ, нийтлэл, зураг, зөвшөөрөл, хэвлэлийн материал", "internal"),
    ("TMP", "Түр ангилал / шалгах", "Ангилал тодорхойгүй, мета өгөгдөл зөрчилтэй, хяналт хүлээж буй", "restricted"),
]

def upgrade() -> None:
    op.create_table(
        "document_categories",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("code", sa.String(8), nullable=False),
        sa.Column("name_mn", sa.String(120), nullable=False),
        sa.Column("description", sa.String(500), nullable=False),
        sa.Column("default_confidentiality", sa.String(24), server_default="internal", nullable=False),
        sa.Column("vocabulary_version", sa.String(24), server_default="proposal-1", nullable=False),
        sa.Column("is_active", sa.Boolean(), server_default=sa.true(), nullable=False),
        sa.Column("approved_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("approved_by_subject", sa.String(255), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("code IN ('GOV','COR','CBA','MTG','LEG','HSE','FIN','MEM','EVD','MED','TMP')", name="ck_document_category_known_code"),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"], name="fk_document_categories_tenant"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "code", name="uq_document_category_tenant_code"),
        sa.UniqueConstraint("tenant_id", "id", name="uq_document_category_tenant_id"),
    )
    op.create_index("ix_document_categories_tenant_id", "document_categories", ["tenant_id"])
    op.create_index("ix_document_category_tenant_active", "document_categories", ["tenant_id", "is_active"])

    op.create_table(
        "document_number_sequences",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("tenant_id", sa.Uuid(), nullable=False),
        sa.Column("year", sa.Integer(), nullable=False),
        sa.Column("direction", sa.String(8), nullable=False),
        sa.Column("category_code", sa.String(8), nullable=False),
        sa.Column("next_value", sa.Integer(), server_default="1", nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.CheckConstraint("year >= 2000 AND year <= 9999", name="ck_document_number_sequence_year"),
        sa.CheckConstraint("direction IN ('IN','OUT','INT','EXT','SYS')", name="ck_document_number_sequence_direction"),
        sa.CheckConstraint("next_value >= 1", name="ck_document_number_sequence_positive"),
        sa.ForeignKeyConstraint(["tenant_id"], ["tenants.id"], name="fk_document_number_sequences_tenant"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("tenant_id", "year", "direction", "category_code", name="uq_document_number_sequence_bucket"),
    )
    op.create_index("ix_document_number_sequences_tenant_id", "document_number_sequences", ["tenant_id"])
    op.create_index("ix_document_number_sequence_tenant", "document_number_sequences", ["tenant_id"])

    bind = op.get_bind()
    tenants = bind.execute(sa.text("SELECT id FROM tenants")).fetchall()
    category_table = sa.table(
        "document_categories",
        sa.column("id", sa.Uuid()), sa.column("tenant_id", sa.Uuid()),
        sa.column("code", sa.String(8)), sa.column("name_mn", sa.String(120)),
        sa.column("description", sa.String(500)), sa.column("default_confidentiality", sa.String(24)),
        sa.column("vocabulary_version", sa.String(24)), sa.column("is_active", sa.Boolean()),
        sa.column("created_at", sa.DateTime(timezone=True)),
    )
    now = datetime.now(timezone.utc)
    rows = [
        {"id": uuid.uuid4(), "tenant_id": tenant[0], "code": code, "name_mn": name,
         "description": description, "default_confidentiality": confidentiality,
         "vocabulary_version": "proposal-1", "is_active": True, "created_at": now}
        for tenant in tenants
        for code, name, description, confidentiality in CATEGORIES
    ]
    if rows:
        bind.execute(category_table.insert(), rows)

def downgrade() -> None:
    op.drop_index("ix_document_number_sequence_tenant", table_name="document_number_sequences")
    op.drop_index("ix_document_number_sequences_tenant_id", table_name="document_number_sequences")
    op.drop_table("document_number_sequences")
    op.drop_index("ix_document_category_tenant_active", table_name="document_categories")
    op.drop_index("ix_document_categories_tenant_id", table_name="document_categories")
    op.drop_table("document_categories")
