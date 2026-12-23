import hashlib
import hmac
import re
import secrets
from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models import APIKey, LogSource


KEY_PATTERN = re.compile(
    r"^ss1_([0-9a-f]{16})_([A-Za-z0-9_-]{43})$"
)


def _utc_datetime(value: datetime) -> datetime:
    """Normalize a datetime to UTC."""
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


def _hash_api_key(plaintext_key: str) -> str:
    """Return the SHA-256 hex digest of an API key."""
    return hashlib.sha256(plaintext_key.encode("utf-8")).hexdigest()


def issue_api_key(
    db: Session,
    source_id,
    expires_at: datetime | None = None,
) -> tuple[str, APIKey]:
    """Generate an API key and store only its SHA-256 hash."""

    source = db.get(LogSource, source_id)

    if source is None:
        raise ValueError("Log source does not exist.")

    if source.status != "active":
        raise ValueError("Cannot issue an API key for an inactive source.")

    if expires_at is not None:
        expires_at = _utc_datetime(expires_at)

        if expires_at <= datetime.now(UTC):
            raise ValueError("API key expiration must be in the future.")

    prefix = secrets.token_hex(8)
    secret = secrets.token_urlsafe(32)
    plaintext_key = f"ss1_{prefix}_{secret}"

    api_key = APIKey(
        source_id=source.id,
        key_prefix=prefix,
        key_hash=_hash_api_key(plaintext_key),
        expires_at=expires_at,
    )

    db.add(api_key)
    db.flush()

    return plaintext_key, api_key


def authenticate_api_key(
    db: Session,
    plaintext_key: str,
    now: datetime | None = None,
) -> LogSource | None:
    """Validate an API key and return its active source."""

    if not isinstance(plaintext_key, str):
        return None

    match = KEY_PATTERN.fullmatch(plaintext_key)

    if match is None:
        return None

    prefix = match.group(1)
    supplied_hash = _hash_api_key(plaintext_key)
    current_time = _utc_datetime(now or datetime.now(UTC))

    statement = (
        select(APIKey, LogSource)
        .join(LogSource, APIKey.source_id == LogSource.id)
        .where(APIKey.key_prefix == prefix)
    )

    candidates = db.execute(statement).all()

    matched = None
    for candidate_key, candidate_source in candidates:
        if hmac.compare_digest(candidate_key.key_hash, supplied_hash):
            matched = (candidate_key, candidate_source)
            break

    if matched is None:
        return None

    api_key, source = matched

    if api_key.revoked_at is not None:
        return None

    if api_key.expires_at is not None:
        if _utc_datetime(api_key.expires_at) <= current_time:
            return None

    if source.status != "active":
        return None

    api_key.last_used_at = current_time
    db.flush()

    return source



def revoke_api_key(
    db: Session,
    api_key_id,
    now: datetime | None = None,
) -> APIKey:
    """Revoke an API key. Repeated revocation is safe and idempotent."""

    api_key = db.get(APIKey, api_key_id)

    if api_key is None:
        raise ValueError("API key does not exist.")

    if api_key.revoked_at is None:
        api_key.revoked_at = _utc_datetime(now or datetime.now(UTC))
        db.flush()

    return api_key
