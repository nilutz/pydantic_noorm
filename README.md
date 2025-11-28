
# Pydantic No orm
Not an orm, but using pydantic to create models and a simple migration scripts using asyncpg

Inside: 

* pydantic
* asyncpg
* python-dotenv for .env support

# Usage

```python

from .model import BaseModel
from .fields import Column

from typing import Optional
import datetime

class Post(BaseModel):
    table_name = "posts"
    id: int = Column(primary_key=True)
    user_id: int
    title: str
    content: Optional[str] = None # Automatically nullable
    created_at: Optional[datetime.datetime] = Column(default="NOW()")

```


Migration file:

```python
"""
Migration: init
Created at: 20251128_092523
"""



from notorm.test import Post

class Migration:
    name = "init"

    async def up(self, conn):
        # Write your "apply migration" SQL here
        sql = Post.get_create_table_sql()
        await conn.execute(sql)

    async def down(self, conn):
        await conn.execute(f"DROP TABLE IF EXISTS {Post.table_name} CASCADE;")
        pass
````

Cli, using .env file

```env
DATABASE_URL=postgresql://postgres:pass@localhost:5432/postgres
MIGRATIONS_DIR=./migrations
```


```sh
(.venv) ➜  pydantic_noorm git:(main) ✗ noorm         

Usage:
    noorm create <migration_name>  # create new migration
    noorm up                        # apply all pending migrations
    noorm down                      # rollback all applied migrations
```


# TODO

* more dbs
* diff for migrations up/down
* different db drivers
* tests
* examples showcasing also get, i.e. using pydantic as models