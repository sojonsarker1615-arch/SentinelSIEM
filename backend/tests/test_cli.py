import os
import re
import subprocess
import sys
from uuid import UUID

import pytest
from sqlalchemy import create_engine, select
from sqlalchemy.orm import Session

from app.core.database import Base
from app.models import APIKey, Host, LogSource


@pytest.fixture
def cli_database(tmp_path):
    database_path = tmp_path / "cli_test.db"
    database_url = f"sqlite:///{database_path}"

    engine = create_engine(database_url)
    Base.metadata.create_all(engine)
    engine.dispose()

    env = os.environ.copy()
    env["SENTINEL_DATABASE_URL"] = database_url

    return database_path, env


def run_cli(env, *arguments):
    return subprocess.run(
        [sys.executable, "-m", "app.cli", *arguments],
        cwd=os.path.dirname(os.path.dirname(__file__)),
        env=env,
        capture_output=True,
        text=True,
        timeout=15,
    )


def test_register_source_creates_host_source_and_key(cli_database):
    database_path, env = cli_database

    result = run_cli(
        env,
        "register-source",
        "--hostname", "ubuntu-test",
        "--operating-system", "Ubuntu 24.04",
        "--ip-address", "192.0.2.20",
        "--source-name", "ssh-auth",
        "--source-type", "linux",
        "--collection-method", "file",
    )

    assert result.returncode == 0, result.stderr
    assert "SOURCE REGISTERED SUCCESSFULLY" in result.stdout

    match = re.search(
        r"ss1_[0-9a-f]{16}_[A-Za-z0-9_-]{43}",
        result.stdout,
    )
    assert match is not None

    plaintext_key = match.group(0)

    engine = create_engine(f"sqlite:///{database_path}")

    with Session(engine) as db:
        host = db.execute(
            select(Host).where(Host.hostname == "ubuntu-test")
        ).scalar_one()

        source = db.execute(
            select(LogSource).where(LogSource.source_name == "ssh-auth")
        ).scalar_one()

        api_key = db.execute(
            select(APIKey).where(APIKey.source_id == source.id)
        ).scalar_one()

        assert source.host_id == host.id
        assert source.status == "active"
        assert api_key.key_hash != plaintext_key
        assert len(api_key.key_hash) == 64
        assert api_key.key_prefix in plaintext_key

    engine.dispose()


def test_duplicate_source_registration_is_rejected(cli_database):
    _, env = cli_database

    arguments = (
        "register-source",
        "--hostname", "ubuntu-test",
        "--operating-system", "Ubuntu",
        "--source-name", "ssh-auth",
        "--source-type", "linux",
        "--collection-method", "file",
    )

    first = run_cli(env, *arguments)
    second = run_cli(env, *arguments)

    assert first.returncode == 0
    assert second.returncode == 1
    assert "already exists" in second.stderr


def test_source_can_be_deactivated_and_activated(cli_database):
    database_path, env = cli_database

    registration = run_cli(
        env,
        "register-source",
        "--hostname", "ubuntu-status",
        "--operating-system", "Ubuntu",
        "--source-name", "ssh-status",
        "--source-type", "linux",
        "--collection-method", "file",
    )

    assert registration.returncode == 0, registration.stderr

    match = re.search(r"Source ID:\s+([0-9a-f-]{36})", registration.stdout)
    assert match is not None
    source_id = match.group(1)

    for status in ("inactive", "active"):
        result = run_cli(
            env,
            "set-source-status",
            "--source-id", source_id,
            "--status", status,
        )
        assert result.returncode == 0, result.stderr

        engine = create_engine(f"sqlite:///{database_path}")
        with Session(engine) as db:
            source = db.get(LogSource, UUID(source_id))
            assert source.status == status
        engine.dispose()


def test_invalid_source_uuid_is_rejected(cli_database):
    _, env = cli_database

    result = run_cli(
        env,
        "set-source-status",
        "--source-id", "not-a-uuid",
        "--status", "inactive",
    )

    assert result.returncode == 1
    assert "Invalid source UUID" in result.stderr


def test_cli_can_revoke_api_key(cli_database):
    database_path, env = cli_database

    registration = run_cli(
        env,
        "register-source",
        "--hostname", "ubuntu-revoke",
        "--operating-system", "Ubuntu",
        "--source-name", "ssh-revoke",
        "--source-type", "linux",
        "--collection-method", "file",
    )

    assert registration.returncode == 0, registration.stderr

    match = re.search(r"Key ID:\s+([0-9a-f-]{36})", registration.stdout)
    assert match is not None
    key_id = match.group(1)

    result = run_cli(
        env,
        "revoke-api-key",
        "--key-id", key_id,
    )

    assert result.returncode == 0, result.stderr
    assert "revoked successfully" in result.stdout

    engine = create_engine(f"sqlite:///{database_path}")
    with Session(engine) as db:
        api_key = db.get(APIKey, UUID(key_id))
        assert api_key is not None
        assert api_key.revoked_at is not None
    engine.dispose()
