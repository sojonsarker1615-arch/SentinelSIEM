import argparse
import json
import sys
from datetime import UTC, datetime, timedelta
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from app.core.database import SessionLocal
from app.models import Host, LogSource
from app.security import issue_api_key, revoke_api_key


def register_source(args):
    try:
        configuration = json.loads(args.configuration)

        if not isinstance(configuration, dict):
            raise ValueError("Configuration must be a JSON object.")

        if args.expires_in_days is not None and args.expires_in_days <= 0:
            raise ValueError("Expiration days must be greater than zero.")

        with SessionLocal() as db:
            host = db.execute(
                select(Host).where(Host.hostname == args.hostname)
            ).scalar_one_or_none()

            if host is None:
                host = Host(
                    hostname=args.hostname,
                    operating_system=args.operating_system,
                    ip_address=args.ip_address,
                    status="active",
                )
                db.add(host)
                db.flush()

            source = LogSource(
                host_id=host.id,
                source_name=args.source_name,
                source_type=args.source_type,
                collection_method=args.collection_method,
                configuration=configuration,
                status="active",
            )
            db.add(source)
            db.flush()

            expires_at = None
            if args.expires_in_days is not None:
                expires_at = datetime.now(UTC) + timedelta(
                    days=args.expires_in_days
                )

            plaintext_key, api_key = issue_api_key(
                db,
                source.id,
                expires_at=expires_at,
            )

            host_id = host.id
            source_id = source.id
            key_id = api_key.id

            db.commit()

        print("\nSOURCE REGISTERED SUCCESSFULLY")
        print(f"Host ID:   {host_id}")
        print(f"Source ID: {source_id}")
        print(f"Key ID:    {key_id}")
        print("\nAPI KEY — DISPLAYED ONLY ONCE:")
        print(plaintext_key)
        print("\nStore this key securely. It cannot be retrieved later.")

    except (ValueError, json.JSONDecodeError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    except IntegrityError:
        print(
            "ERROR: A source with this name already exists on this host.",
            file=sys.stderr,
        )
        return 1
    except SQLAlchemyError:
        print("ERROR: Database operation failed.", file=sys.stderr)
        return 1

    return 0


def set_source_status(args):
    try:
        source_id = UUID(args.source_id)

        with SessionLocal() as db:
            source = db.get(LogSource, source_id)

            if source is None:
                print("ERROR: Log source not found.", file=sys.stderr)
                return 1

            source.status = args.status
            db.commit()

        print(f"Source {source_id} status updated to: {args.status}")
        return 0

    except ValueError:
        print("ERROR: Invalid source UUID.", file=sys.stderr)
        return 1
    except SQLAlchemyError:
        print("ERROR: Database operation failed.", file=sys.stderr)
        return 1



def revoke_key(args):
    try:
        key_id = UUID(args.key_id)

        with SessionLocal() as db:
            api_key = revoke_api_key(db, key_id)
            revoked_key_id = api_key.id
            db.commit()

        print(f"API key revoked successfully: {revoked_key_id}")
        return 0

    except ValueError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    except SQLAlchemyError:
        print("ERROR: Database operation failed.", file=sys.stderr)
        return 1


def main():
    parser = argparse.ArgumentParser(
        description="SentinelSIEM local source management CLI"
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    register = subparsers.add_parser(
        "register-source",
        help="Register a host and its log source",
    )
    register.add_argument("--hostname", required=True)
    register.add_argument("--operating-system", required=True)
    register.add_argument("--ip-address")
    register.add_argument("--source-name", required=True)
    register.add_argument("--source-type", required=True)
    register.add_argument("--collection-method", required=True)
    register.add_argument("--configuration", default="{}")
    register.add_argument("--expires-in-days", type=int)
    register.set_defaults(func=register_source)

    status = subparsers.add_parser(
        "set-source-status",
        help="Activate or deactivate a log source",
    )
    status.add_argument("--source-id", required=True)
    status.add_argument(
        "--status",
        required=True,
        choices=["active", "inactive"],
    )
    status.set_defaults(func=set_source_status)

    revoke = subparsers.add_parser(
        "revoke-api-key",
        help="Revoke an API key",
    )
    revoke.add_argument("--key-id", required=True)
    revoke.set_defaults(func=revoke_key)

    args = parser.parse_args()
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
