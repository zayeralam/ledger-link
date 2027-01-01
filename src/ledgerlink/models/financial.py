"""Tenant-scoped canonical financial records with source provenance."""

from datetime import date, datetime
from decimal import Decimal
from uuid import UUID, uuid4

from sqlalchemy import (
    CheckConstraint,
    Date,
    DateTime,
    ForeignKey,
    ForeignKeyConstraint,
    Index,
    Numeric,
    String,
    UniqueConstraint,
    Uuid,
    func,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from ledgerlink.database.base import Base
from ledgerlink.models.identity import Organization


class ExternalAccount(Base):
    """An account in an external financial system, scoped to one organization."""

    __tablename__ = "external_accounts"
    __table_args__ = (
        UniqueConstraint("organization_id", "id", name="uq_external_accounts_org_id"),
        UniqueConstraint(
            "organization_id",
            "source_system",
            "external_account_id",
            name="uq_external_accounts_source_identity",
        ),
        CheckConstraint(
            "source_system IN ('csv', 'quickbooks', 'xero', 'stripe', 'manual')",
            name="ck_external_accounts_source_system",
        ),
        CheckConstraint(
            "length(trim(external_account_id)) > 0",
            name="ck_external_accounts_external_id_nonempty",
        ),
        CheckConstraint(
            "length(trim(display_name)) > 0",
            name="ck_external_accounts_display_name_nonempty",
        ),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    organization_id: Mapped[UUID] = mapped_column(
        Uuid(as_uuid=True), ForeignKey("organizations.id", ondelete="CASCADE"), nullable=False
    )
    source_system: Mapped[str] = mapped_column(String(20), nullable=False)
    external_account_id: Mapped[str] = mapped_column(String(255), nullable=False)
    display_name: Mapped[str] = mapped_column(String(200), nullable=False)
    account_type: Mapped[str | None] = mapped_column(String(50), nullable=True)
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    organization: Mapped["Organization"] = relationship()
    transactions: Mapped[list["FinancialTransaction"]] = relationship(
        back_populates="external_account"
    )


class FinancialTransaction(Base):
    """A normalized financial transaction retaining its external source identity."""

    __tablename__ = "financial_transactions"
    __table_args__ = (
        ForeignKeyConstraint(
            ["organization_id", "external_account_id"],
            ["external_accounts.organization_id", "external_accounts.id"],
            name="fk_financial_transactions_org_external_account",
            ondelete="CASCADE",
        ),
        UniqueConstraint(
            "organization_id",
            "external_account_id",
            "external_record_id",
            name="uq_financial_transactions_source_record",
        ),
        CheckConstraint(
            "length(currency) = 3 AND currency = upper(currency)",
            name="ck_financial_transactions_currency_iso_shape",
        ),
        CheckConstraint(
            "status IN ('pending', 'posted', 'voided')",
            name="ck_financial_transactions_status",
        ),
        CheckConstraint(
            "length(trim(external_record_id)) > 0",
            name="ck_financial_transactions_external_id_nonempty",
        ),
        Index(
            "ix_financial_transactions_org_date",
            "organization_id",
            "transaction_date",
        ),
        Index(
            "ix_financial_transactions_org_currency",
            "organization_id",
            "currency",
        ),
    )

    id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), primary_key=True, default=uuid4)
    organization_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), nullable=False)
    external_account_id: Mapped[UUID] = mapped_column(Uuid(as_uuid=True), nullable=False)
    external_record_id: Mapped[str] = mapped_column(String(255), nullable=False)
    transaction_date: Mapped[date] = mapped_column(Date, nullable=False)
    description: Mapped[str] = mapped_column(String(500), nullable=False, default="")
    amount: Mapped[Decimal] = mapped_column(Numeric(20, 6, asdecimal=True), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    status: Mapped[str] = mapped_column(String(20), nullable=False, default="posted")
    source_created_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True), nullable=True
    )
    ingested_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), nullable=False, server_default=func.now()
    )

    external_account: Mapped[ExternalAccount] = relationship(back_populates="transactions")
