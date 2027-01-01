"""Tests for canonical financial records and tenant-safe source identity."""

from datetime import date
from decimal import Decimal
from uuid import uuid4

import pytest
from sqlalchemy import create_engine, event
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ledgerlink.database.base import Base
from ledgerlink.models import ExternalAccount, FinancialTransaction, Organization


@pytest.fixture
def session():
    engine = create_engine("sqlite+pysqlite:///:memory:")

    @event.listens_for(engine, "connect")
    def enable_foreign_keys(dbapi_connection, _connection_record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(engine)
    with Session(engine) as db:
        yield db
    engine.dispose()


def create_source_account(
    session: Session,
    *,
    organization: Organization | None = None,
    external_id: str = "stripe-acct-001",
) -> ExternalAccount:
    """Persist a source account and its owning organization."""
    organization = organization or Organization(name="Acme", slug=f"acme-{uuid4().hex[:8]}")
    account = ExternalAccount(
        organization=organization,
        source_system="stripe",
        external_account_id=external_id,
        display_name="Acme Stripe",
        account_type="payments",
    )
    session.add(account)
    session.flush()
    return account


def create_transaction(
    account: ExternalAccount,
    *,
    external_record_id: str = "ch_001",
    amount: Decimal = Decimal("1234.560000"),
    currency: str = "USD",
) -> FinancialTransaction:
    """Build a canonical transaction with explicit decimal amount and currency."""
    return FinancialTransaction(
        organization_id=account.organization_id,
        external_account_id=account.id,
        external_record_id=external_record_id,
        transaction_date=date(2026, 12, 31),
        description="Customer payment",
        amount=amount,
        currency=currency,
        status="posted",
    )


def test_financial_transaction_preserves_decimal_and_source_identity(session: Session) -> None:
    account = create_source_account(session)
    transaction = create_transaction(account)
    session.add(transaction)
    session.commit()
    session.refresh(transaction)

    assert transaction.amount == Decimal("1234.560000")
    assert transaction.currency == "USD"
    assert transaction.external_record_id == "ch_001"
    assert transaction.external_account.organization_id == account.organization_id


def test_duplicate_source_record_is_rejected(session: Session) -> None:
    account = create_source_account(session)
    session.add_all(
        [
            create_transaction(account, external_record_id="same-source-id"),
            create_transaction(account, external_record_id="same-source-id"),
        ]
    )

    with pytest.raises(IntegrityError):
        session.commit()


def test_currency_must_be_three_uppercase_characters(session: Session) -> None:
    account = create_source_account(session)
    session.add(create_transaction(account, currency="usd"))

    with pytest.raises(IntegrityError):
        session.commit()


def test_transaction_cannot_reference_another_organizations_account(
    session: Session,
) -> None:
    first_account = create_source_account(session)
    other_organization = Organization(name="Other", slug=f"other-{uuid4().hex[:8]}")
    session.add(other_organization)
    session.flush()

    invalid = FinancialTransaction(
        organization_id=other_organization.id,
        external_account_id=first_account.id,
        external_record_id="cross-tenant-record",
        transaction_date=date(2026, 12, 31),
        description="Must be rejected",
        amount=Decimal("10.00"),
        currency="USD",
        status="posted",
    )
    session.add(invalid)

    with pytest.raises(IntegrityError):
        session.commit()


def test_duplicate_external_account_identity_is_rejected(session: Session) -> None:
    organization = Organization(name="Acme", slug=f"acme-{uuid4().hex[:8]}")
    session.add(organization)
    session.flush()
    session.add_all(
        [
            ExternalAccount(
                organization_id=organization.id,
                source_system="xero",
                external_account_id="account-01",
                display_name="Xero bank",
            ),
            ExternalAccount(
                organization_id=organization.id,
                source_system="xero",
                external_account_id="account-01",
                display_name="Duplicate Xero bank",
            ),
        ]
    )

    with pytest.raises(IntegrityError):
        session.commit()
