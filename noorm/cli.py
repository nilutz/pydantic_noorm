# pydantic_noorm/cli.py

import asyncio
import sys

from .migrate_cli_create import create_migration
from .migrate_runner import migrate


def print_usage():
    print("""
Usage:
    norm create <migration_name>  # create new migration
    norm up                        # apply all pending migrations
    norm down                      # rollback all applied migrations
""")


def main():
    if len(sys.argv) < 2:
        print_usage()
        sys.exit(1)

    command = sys.argv[1].lower()

    if command == "create":
        if len(sys.argv) < 3:
            print("Error: Migration name is required for 'create'")
            sys.exit(1)
        migration_name = sys.argv[2]
        create_migration(migration_name)

    elif command in ("up", "upgrade"):
        print("Applying migrations...")
        asyncio.run(migrate(up=True))

    elif command in ("down", "downgrade"):
        print("Rolling back migrations...")
        asyncio.run(migrate(up=False))

    else:
        print(f"Unknown command: {command}")
        print_usage()
        sys.exit(1)
