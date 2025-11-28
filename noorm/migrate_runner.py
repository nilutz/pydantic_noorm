import hashlib
import importlib
import os
from datetime import datetime

import asyncpg

MIGRATIONS_DIR = os.getenv("MIGRATIONS_DIR", "migrations")
DATABASE_URL = os.getenv("DATABASE_URL", "")


async def ensure_migrations_table(conn):
    await conn.execute("""
        CREATE TABLE IF NOT EXISTS migrations (
            id SERIAL PRIMARY KEY,
            name TEXT NOT NULL UNIQUE,
            hash TEXT NOT NULL,
            applied_at TIMESTAMPTZ NOT NULL DEFAULT NOW()
        );
    """)


def file_hash(file_path):
    with open(file_path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


async def get_applied_migrations(conn):
    rows = await conn.fetch("SELECT name, hash FROM migrations ORDER BY id")
    return {row["name"]: row["hash"] for row in rows}


async def migrate(up=True):
    conn = await asyncpg.connect(DATABASE_URL)
    await ensure_migrations_table(conn)

    files = sorted(f for f in os.listdir(MIGRATIONS_DIR) if f.endswith(".py"))
    applied = await get_applied_migrations(conn)

    for file in files:
        mod_name = file[:-3]
        mod = importlib.import_module(f"notorm.migrations.{mod_name}")
        migration = mod.Migration()
        path = os.path.join(MIGRATIONS_DIR, file)
        hash_val = file_hash(path)

        if up and migration.name not in applied:
            print(f"Applying {migration.name}")
            await migration.up(conn)
            await conn.execute(
                "INSERT INTO migrations(name, hash, applied_at) VALUES($1, $2, $3)",
                migration.name,
                hash_val,
                datetime.utcnow(),
            )
        elif up and applied.get(migration.name) != hash_val:
            print(f"Migration {migration.name} changed! Current hash differs from applied hash.")
            # Optionally raise or reapply

        elif not up and migration.name in applied:
            print(f"Reverting {migration.name}")
            await migration.down(conn)
            await conn.execute("DELETE FROM migrations WHERE name=$1", migration.name)

    await conn.close()
