from typing import Union, get_args, get_origin

from .dbs.postgres import python_to_db
from .fields import Column


class BaseModelMeta(type):
    def __new__(cls, name, bases, attrs):
        annotations = attrs.get("__annotations__", {})
        fields = {}

        for field_name, field_type in annotations.items():
            # Detect if the field is Optional
            nullable = True
            origin = get_origin(field_type)
            args = get_args(field_type)
            if origin is Union and type(None) in args:
                # Optional[...] detected
                actual_type = [a for a in args if a is not type(None)][0]
            else:
                actual_type = field_type
                nullable = False  # not Optional → NOT NULL

            # If a Column instance is provided, override defaults
            col_value = attrs.get(field_name)
            if isinstance(col_value, Column):
                column = col_value
                if column.nullable is None:
                    column.nullable = nullable
            else:
                column = Column(nullable=nullable)

            # Store Python type for later conversions
            column._python_type = actual_type
            # Map to Postgres type
            column._pg_type = python_to_db.get(actual_type, "TEXT")
            fields[field_name] = column

        attrs["_fields"] = fields
        return super().__new__(cls, name, bases, attrs)


class BaseModel(metaclass=BaseModelMeta):
    table_name: str

    def __init__(self, **kwargs):
        for field_name in self._fields:
            setattr(self, field_name, kwargs.get(field_name))

    @classmethod
    def from_record(cls, record: dict):
        """Create an instance from a dict (e.g., asyncpg Record)."""
        return cls(**dict(record))

    @classmethod
    def get_create_table_sql(cls):
        """Create SQL for that model/table"""
        cols = []
        for name, column in cls._fields.items():
            parts = [name, column._pg_type]
            if column.primary_key:
                parts.append("PRIMARY KEY")
            if not column.nullable:
                parts.append("NOT NULL")
            if column.default is not None:
                parts.append(f"DEFAULT {column.default}")
            if column.references:
                parts.append(f"REFERENCES {column.references}")
            cols.append(" ".join(parts))
        return f"CREATE TABLE IF NOT EXISTS {cls.table_name} ({', '.join(cols)});"
