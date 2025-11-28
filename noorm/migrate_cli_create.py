import hashlib
import os
import sys
from datetime import datetime

MIGRATIONS_DIR = os.getenv("MIGRATIONS_DIR", "migrations")

MIGRATION_TEMPLATE = """\"\"\"
Migration: {name}
Created at: {timestamp}
\"\"\"

class Migration:
    name = "{name}"

    async def up(self, conn):
        # Write your "apply migration" SQL here
        # I.e.:
        # sql = Post.get_create_table_sql()
        # await conn.execute(sql)
        # create indexes, etc by hand here
        pass

    async def down(self, conn):
        # Write your "rollback migration" SQL here
        pass
"""


def generate_hash(content: str) -> str:
    return hashlib.sha256(content.encode()).hexdigest()


def create_migration(name: str):
    if not os.path.exists(MIGRATIONS_DIR):
        os.makedirs(MIGRATIONS_DIR)

    timestamp = datetime.utcnow().strftime("%Y%m%d_%H%M%S")
    filename = f"{timestamp}_{name}.py"
    filepath = os.path.join(MIGRATIONS_DIR, filename)

    content = MIGRATION_TEMPLATE.format(name=name, timestamp=timestamp)
    file_hash = generate_hash(content)

    with open(filepath, "w") as f:
        f.write(content)

    print(f"Migration created: {filepath}")
    print(f"Initial hash: {file_hash}")


if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("Usage: python migrate_cli.py <migration_name>")
        sys.exit(1)

    migration_name = sys.argv[1]
    create_migration(migration_name)
