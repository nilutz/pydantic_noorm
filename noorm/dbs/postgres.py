import datetime
import decimal
import uuid

# Base mapping for primitive types
python_to_db = {
    int: "INTEGER",
    float: "DOUBLE PRECISION",
    bool: "BOOLEAN",
    str: "TEXT",
    bytes: "BYTEA",
    datetime.date: "DATE",
    datetime.time: "TIME",
    datetime.datetime: "TIMESTAMP",
    decimal.Decimal: "NUMERIC",
    uuid.UUID: "UUID",
}

# Mapping for JSON-like Python objects
python_to_db_json = {
    dict: "JSONB",
    list: "JSONB",
}

# Base mapping from DB to primitive types
db_to_python = {
    "smallint": int,
    "integer": int,
    "bigint": int,
    "serial": int,
    "bigserial": int,
    "real": float,
    "double precision": float,
    "numeric": decimal.Decimal,
    "decimal": decimal.Decimal,
    "boolean": bool,
    "text": str,
    "varchar": str,
    "char": str,
    "uuid": uuid.UUID,
    "bytea": bytes,
    "date": datetime.date,
    "time": datetime.time,
    "timestamp": datetime.datetime,
    "timestamptz": datetime.datetime,
    "json": dict,
    "jsonb": dict,
}
