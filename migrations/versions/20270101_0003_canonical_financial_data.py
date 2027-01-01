"""Add tenant-scoped external accounts and canonical transactions."""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op

revision: str = "20270101_0003"
down_revision: str | None = "20270101_0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def upgrade() -> None:
    op.create_table(
        "external_accounts",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("source_system", sa.String(length=20), nullable=False),
        sa.Column("external_account_id", sa.String(length=255), nullable=False),
        sa.Column("display_name", sa.String(length=200), nullable=False),
        sa.Column("account_type", sa.String(length=50), nullable=True),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint(
            "source_system IN ('csv', 'quickbooks', 'xero', 'stripe', 'manual')",
            name="ck_external_accounts_source_system",
        ),
        sa.CheckConstraint(
            "length(trim(external_account_id)) > 0",
            name="ck_external_accounts_external_id_nonempty",
        ),
        sa.CheckConstraint(
            "length(trim(display_name)) > 0",
            name="ck_external_accounts_display_name_nonempty",
        ),
        sa.ForeignKeyConstraint(["organization_id"], ["organizations.id"], ondelete="CASCADE"),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint("organization_id", "id", name="uq_external_accounts_org_id"),
        sa.UniqueConstraint(
            "organization_id",
            "source_system",
            "external_account_id",
            name="uq_external_accounts_source_identity",
        ),
    )
    op.create_table(
        "financial_transactions",
        sa.Column("id", sa.Uuid(), nullable=False),
        sa.Column("organization_id", sa.Uuid(), nullable=False),
        sa.Column("external_account_id", sa.Uuid(), nullable=False),
        sa.Column("external_record_id", sa.String(length=255), nullable=False),
        sa.Column("transaction_date", sa.Date(), nullable=False),
        sa.Column("description", sa.String(length=500), nullable=False),
        sa.Column("amount", sa.Numeric(precision=20, scale=6), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("status", sa.String(length=20), nullable=False),
        sa.Column("source_created_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column(
            "ingested_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.CheckConstraint(
            "length(currency) = 3 AND currency = upper(currency)",
            name="ck_financial_transactions_currency_iso_shape",
        ),
        sa.CheckConstraint(
            "status IN ('pending', 'posted', 'voided')",
            name="ck_financial_transactions_status",
        ),
        sa.CheckConstraint(
            "length(trim(external_record_id)) > 0",
            name="ck_financial_transactions_external_id_nonempty",
        ),
        sa.ForeignKeyConstraint(
            ["organization_id", "external_account_id"],
            ["external_accounts.organization_id", "external_accounts.id"],
            name="fk_financial_transactions_org_external_account",
            ondelete="CASCADE",
        ),
        sa.PrimaryKeyConstraint("id"),
        sa.UniqueConstraint(
            "organization_id",
            "external_account_id",
            "external_record_id",
            name="uq_financial_transactions_source_record",
        ),
    )
    op.create_index(
        "ix_financial_transactions_org_date",
        "financial_transactions",
        ["organization_id", "transaction_date"],
        unique=False,
    )
    op.create_index(
        "ix_financial_transactions_org_currency",
        "financial_transactions",
        ["organization_id", "currency"],
        unique=False,
    )


def downgrade() -> None:
    op.drop_index("ix_financial_transactions_org_currency", table_name="financial_transactions")
    op.drop_index("ix_financial_transactions_org_date", table_name="financial_transactions")
    op.drop_table("financial_transactions")
    op.drop_table("external_accounts")
