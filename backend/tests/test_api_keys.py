import hashlib
import re
import uuid
from datetime import UTC, datetime, timedelta

import pytest
from sqlalchemy import create_engine, select, event
from sqlalchemy.orm import sessionmaker

from app.core.database import Base
from app.models import APIKey, Host, LogSource
from app.security import authenticate_api_key, issue_api_key, revoke_api_key


@pytest.fixture
def db_session(tmp_path):
    database_path = tmp_path / "test_api_keys.db"

    test_engine = create_engine(
        f"sqlite:///{database_path}",
        connect_args={"check_same_thread": False},
    )

    @event.listens_for(test_engine, "connect")
    def enable_foreign_keys(connection, record):
        cursor = connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

    Base.metadata.create_all(test_engine)

    TestSession = sessionmaker(
        bind=test_engine,
        autoflush=False,
        expire_on_commit=False,
    )

    with TestSession() as session:
        yield session

    test_engine.dispose()


@pytest.fixture
def active_source(db_session):
    host = Host(
        hostname="test-ubuntu",
        operating_system="Ubuntu",
        ip_address="192.0.2.10",
        status="active",
    )
    db_session.add(host)
    db_session.flush()

    source = LogSource(
        host_id=host.id,
        source_name="test-ssh",
        source_type="linux",
        collection_method="file",
        configuration={},
        status="active",
    )
    db_session.add(source)
    db_session.flush()

    return source


def test_issue_api_key_stores_only_hash(db_session, active_source):
    plaintext, api_key = issue_api_key(db_session, active_source.id)

    assert re.fullmatch(
        r"ss1_[0-9a-f]{16}_[A-Za-z0-9_-]{43}",
        plaintext,
    )

    expected_hash = hashlib.sha256(
        plaintext.encode("utf-8")
    ).hexdigest()

    assert api_key.key_hash == expected_hash
    assert plaintext != api_key.key_hash
    assert api_key.key_prefix in plaintext


def test_valid_api_key_is_accepted(db_session, active_source):
    plaintext, _ = issue_api_key(db_session, active_source.id)

    result = authenticate_api_key(db_session, plaintext)

    assert result is not None
    assert result.id == active_source.id


def test_successful_authentication_updates_last_used(
    db_session, active_source
):
    plaintext, api_key = issue_api_key(db_session, active_source.id)

    fixed_time = datetime(2026, 12, 23, 10, 0, tzinfo=UTC)

    result = authenticate_api_key(
        db_session,
        plaintext,
        now=fixed_time,
    )

    assert result is not None
    assert api_key.last_used_at == fixed_time


def test_invalid_api_key_is_rejected(db_session, active_source):
    plaintext, _ = issue_api_key(db_session, active_source.id)

    altered_key = plaintext[:-1] + (
        "A" if plaintext[-1] != "A" else "B"
    )

    assert authenticate_api_key(db_session, altered_key) is None


def test_malformed_api_key_is_rejected(db_session):
    assert authenticate_api_key(db_session, "invalid-key") is None


def test_expired_api_key_is_rejected(db_session, active_source):
    plaintext, api_key = issue_api_key(
        db_session,
        active_source.id,
        expires_at=datetime.now(UTC) + timedelta(days=1),
    )

    api_key.expires_at = datetime.now(UTC) - timedelta(days=1)
    db_session.flush()

    assert authenticate_api_key(db_session, plaintext) is None


def test_revoked_api_key_is_rejected(db_session, active_source):
    plaintext, api_key = issue_api_key(db_session, active_source.id)

    api_key.revoked_at = datetime.now(UTC)
    db_session.flush()

    assert authenticate_api_key(db_session, plaintext) is None


def test_inactive_source_key_is_rejected(db_session, active_source):
    plaintext, _ = issue_api_key(db_session, active_source.id)

    active_source.status = "inactive"
    db_session.flush()

    assert authenticate_api_key(db_session, plaintext) is None


def test_key_for_nonexistent_source_is_rejected(db_session):
    with pytest.raises(ValueError, match="does not exist"):
        issue_api_key(db_session, uuid.uuid4())


def test_key_cannot_be_issued_to_inactive_source(
    db_session, active_source
):
    active_source.status = "inactive"
    db_session.flush()

    with pytest.raises(ValueError, match="inactive source"):
        issue_api_key(db_session, active_source.id)


def test_past_expiration_is_rejected(db_session, active_source):
    expiration = datetime.now(UTC) - timedelta(seconds=1)

    with pytest.raises(ValueError, match="future"):
        issue_api_key(
            db_session,
            active_source.id,
            expires_at=expiration,
        )


def test_database_does_not_store_plaintext_key(
    db_session, active_source
):
    plaintext, api_key = issue_api_key(db_session, active_source.id)

    stored_key = db_session.execute(
        select(APIKey).where(APIKey.id == api_key.id)
    ).scalar_one()

    assert plaintext not in stored_key.key_hash
    assert stored_key.key_hash == hashlib.sha256(
        plaintext.encode("utf-8")
    ).hexdigest()


def test_revoke_api_key_blocks_authentication(db_session, active_source):
    plaintext, api_key = issue_api_key(db_session, active_source.id)
    revoked_at = datetime.now(UTC)

    result = revoke_api_key(db_session, api_key.id, now=revoked_at)

    assert result.revoked_at == revoked_at
    assert authenticate_api_key(db_session, plaintext) is None


def test_revoke_api_key_is_idempotent(db_session, active_source):
    _, api_key = issue_api_key(db_session, active_source.id)

    first = revoke_api_key(db_session, api_key.id)
    original_revoked_at = first.revoked_at

    second = revoke_api_key(db_session, api_key.id)

    assert second.revoked_at == original_revoked_at


def test_revoke_nonexistent_api_key_raises_value_error(db_session):
    with pytest.raises(ValueError, match="does not exist"):
        revoke_api_key(db_session, uuid.uuid4())
