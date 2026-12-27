import json
import os
import shutil
import sqlite3
from datetime import date, datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
from sqlalchemy import create_engine, inspect, text
from sqlalchemy.engine import URL
from langchain_community.utilities import SQLDatabase
from app.core.config import settings

FORBIDDEN_MONGO_STAGES = {"$out", "$merge", "$where", "$function", "$accumulator"}


def _serialize_mongo_value(val: Any) -> Any:
    """Convert BSON/Python values into JSON-serializable values."""
    if val is None or isinstance(val, (str, int, float, bool)):
        return val
    if isinstance(val, (datetime, date)):
        return val.isoformat()
    if isinstance(val, dict):
        return {str(k): _serialize_mongo_value(v) for k, v in val.items()}
    if isinstance(val, list):
        return [_serialize_mongo_value(v) for v in val]
    # Handles ObjectId, Decimal128, bytes, etc.
    return str(val)


def _flatten_cell(val: Any) -> Any:
    """Keep table cells scalar-friendly for DataTable, Chart, and CSV/Excel exports."""
    serialized = _serialize_mongo_value(val)
    if isinstance(serialized, (dict, list)):
        return json.dumps(serialized, ensure_ascii=False)
    return serialized


def _validate_mongo_spec(spec: Dict[str, Any], read_only: bool = True) -> None:
    """Reject unsafe MongoDB operations/stages without using eval/exec."""
    if not isinstance(spec, dict):
        raise ValueError("MongoDB query must be a JSON object.")

    op = str(spec.get("operation", "find")).lower()
    allowed_ops = {"find", "aggregate", "count"}
    if op not in allowed_ops:
        raise ValueError(
            f"Unsupported MongoDB operation '{op}'. Allowed operations: {', '.join(sorted(allowed_ops))}."
        )

    if not spec.get("collection"):
        raise ValueError("MongoDB query JSON must include a non-empty 'collection' field.")

    def _scan(obj: Any) -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in FORBIDDEN_MONGO_STAGES:
                    if read_only or k in {"$where", "$function", "$accumulator"}:
                        raise ValueError(f"MongoDB operator/stage '{k}' is blocked by Security Guardrails.")
                _scan(v)
        elif isinstance(obj, list):
            for item in obj:
                _scan(item)

    _scan(spec)

class DatabaseManager:
    """Manages database connections, schemas, and direct execution."""

    @staticmethod
    def resolve_sqlite_path(sqlite_path: Optional[str] = None, require_exists: bool = True) -> Path:
        """Resolve a SQLite file inside the configured data directory.

        Paths are interpreted on the server, never on the user's laptop. Restricting
        them to SQLITE_DATA_DIR prevents a public API caller from opening arbitrary
        files on the application container.
        """
        data_dir = Path(settings.SQLITE_DATA_DIR).expanduser().resolve()
        requested = Path(sqlite_path).expanduser() if sqlite_path else Path(settings.DEFAULT_SQLITE_PATH).expanduser()

        if not requested.is_absolute():
            requested = data_dir / requested

        resolved = requested.resolve()
        if resolved != data_dir and data_dir not in resolved.parents:
            raise ValueError(
                f"SQLite database path must be inside the configured data directory: {data_dir}"
            )

        if require_exists and (not resolved.exists() or not resolved.is_file()):
            raise FileNotFoundError(
                f"SQLite database file not found: {resolved}. "
                "On Render, place the database on the mounted persistent disk or leave the path blank to use the default database."
            )

        return resolved

    @staticmethod
    def ensure_default_sqlite_database() -> Path:
        """Create the configured default DB from the bundled sample only when absent.

        This is useful when a Render Persistent Disk is mounted over an empty
        directory. Existing user data is never overwritten.
        """
        target = DatabaseManager.resolve_sqlite_path(require_exists=False)
        target.parent.mkdir(parents=True, exist_ok=True)

        if not target.exists():
            bundled_sample = Path(__file__).resolve().parents[2] / "data" / "student.db"
            if not bundled_sample.is_file():
                raise FileNotFoundError(
                    f"Bundled SQLite sample database is missing: {bundled_sample}"
                )
            if bundled_sample.resolve() != target:
                shutil.copy2(bundled_sample, target)

        if not target.is_file():
            raise FileNotFoundError(f"SQLite database is not a file: {target}")

        return target

    @staticmethod
    def _sqlite_engine(sqlite_path: Optional[str] = None, read_only: bool = False):
        path = DatabaseManager.resolve_sqlite_path(sqlite_path)
        if read_only:
            # as_uri() safely handles spaces, #, and other special characters.
            sqlite_uri = f"{path.as_uri()}?mode=ro"
            creator = lambda: sqlite3.connect(
                sqlite_uri, uri=True, check_same_thread=False, timeout=10
            )
            return create_engine("sqlite://", creator=creator, pool_pre_ping=True)

        return create_engine(
            URL.create("sqlite", database=str(path)),
            connect_args={"check_same_thread": False, "timeout": 10},
            pool_pre_ping=True,
        )

    @staticmethod
    def _mysql_engine(
        mysql_host: Optional[str] = None,
        mysql_user: Optional[str] = None,
        mysql_password: Optional[str] = None,
        mysql_db: Optional[str] = None,
        mysql_port: int = 3306,
    ):
        """Build a MySQL engine safely, including credentials with URL special characters."""
        if not mysql_host or not mysql_user or not mysql_db:
            raise ValueError("MySQL host, username, and database name are required")

        try:
            port = int(mysql_port or 3306)
        except (TypeError, ValueError):
            raise ValueError("MySQL port must be a valid integer")

        if not 1 <= port <= 65535:
            raise ValueError("MySQL port must be between 1 and 65535")

        url = URL.create(
            drivername="mysql+mysqlconnector",
            username=mysql_user,
            password=mysql_password or "",
            host=mysql_host,
            port=port,
            database=mysql_db,
        )
        return create_engine(url, pool_pre_ping=True, pool_recycle=1800, connect_args={"connection_timeout": 10})

    @staticmethod
    def get_sql_database(
        db_type: str = "sqlite",
        sqlite_path: Optional[str] = None,
        mysql_host: Optional[str] = None,
        mysql_user: Optional[str] = None,
        mysql_password: Optional[str] = None,
        mysql_db: Optional[str] = None,
        mysql_port: int = 3306
    ) -> SQLDatabase:
        if db_type == "sqlite":
            return SQLDatabase(DatabaseManager._sqlite_engine(sqlite_path, read_only=True))
        elif db_type == "mysql":
            engine = DatabaseManager._mysql_engine(
                mysql_host, mysql_user, mysql_password, mysql_db, mysql_port
            )
            return SQLDatabase(engine)
        else:
            raise ValueError(f"Unsupported SQL DB type: {db_type}")

    @staticmethod
    def _get_mongo_client(mongo_uri: str):
        """Creates a MongoClient with certifi CA bundle for TLS/Atlas URIs."""
        from pymongo import MongoClient
        import certifi
        client_kwargs: Dict[str, Any] = {"serverSelectionTimeoutMS": 5000}
        lower_uri = mongo_uri.lower()
        if (
            lower_uri.startswith("mongodb+srv://")
            or "tls=true" in lower_uri
            or "ssl=true" in lower_uri
        ):
            client_kwargs["tlsCAFile"] = certifi.where()
        return MongoClient(mongo_uri, **client_kwargs)

    @staticmethod
    def inspect_schema(
        db_type: str = "sqlite",
        sqlite_path: Optional[str] = None,
        mysql_host: Optional[str] = None,
        mysql_user: Optional[str] = None,
        mysql_password: Optional[str] = None,
        mysql_db: Optional[str] = None,
        mysql_port: int = 3306,
        mongo_uri: Optional[str] = None,
        mongo_db_name: Optional[str] = None
    ) -> Dict[str, Any]:
        """Returns deep structural schema including tables, columns, types, sample data, and row counts."""
        if db_type == "mongodb":
            if not mongo_uri or not mongo_db_name:
                raise ValueError("MongoDB URI and DB Name required")
            client = DatabaseManager._get_mongo_client(mongo_uri)
            try:
                db = client[mongo_db_name]
                collections_data = []
                for col_name in db.list_collection_names():
                    count = db[col_name].count_documents({})
                    raw_samples = list(db[col_name].find({}, {"_id": 0}).limit(5))
                    samples = [_serialize_mongo_value(doc) for doc in raw_samples]
                    # Deduce union of fields across all sampled documents
                    seen_fields: Dict[str, str] = {}
                    for doc in raw_samples:
                        for k, v in doc.items():
                            if k not in seen_fields:
                                seen_fields[k] = type(v).__name__
                    fields = [{"name": k, "type": t} for k, t in seen_fields.items()]
                    collections_data.append({
                        "name": col_name,
                        "rowCount": count,
                        "columns": fields,
                        "sampleData": samples
                    })
                return {"type": "mongodb", "database": mongo_db_name, "tables": collections_data}
            finally:
                client.close()

        # SQL Inspection (SQLite / MySQL)
        if db_type == "sqlite":
            engine = DatabaseManager._sqlite_engine(sqlite_path, read_only=True)
        elif db_type == "mysql":
            engine = DatabaseManager._mysql_engine(
                mysql_host, mysql_user, mysql_password, mysql_db, mysql_port
            )
        else:
            raise ValueError(f"Unsupported database type: {db_type}")

        inspector = inspect(engine)
        tables_data = []
        try:
            with engine.connect() as conn:
                for table_name in inspector.get_table_names():
                    quoted_table = engine.dialect.identifier_preparer.quote(table_name)
                    cols = inspector.get_columns(table_name)
                    formatted_cols = [
                        {
                            "name": c["name"],
                            "type": str(c["type"]),
                            "nullable": c.get("nullable", True),
                            "primaryKey": bool(c.get("primary_key", False))
                        }
                        for c in cols
                    ]
                    try:
                        count_res = conn.execute(text(f"SELECT COUNT(*) FROM {quoted_table}")).scalar()
                    except Exception:
                        count_res = 0

                    try:
                        sample_res = conn.execute(text(f"SELECT * FROM {quoted_table} LIMIT 5"))
                        keys = sample_res.keys()
                        sample_rows = [dict(zip(keys, row)) for row in sample_res.fetchall()]
                    except Exception:
                        sample_rows = []

                    fks = inspector.get_foreign_keys(table_name)
                    formatted_fks = [
                        {
                            "constrained_columns": fk.get("constrained_columns"),
                            "referred_table": fk.get("referred_table"),
                            "referred_columns": fk.get("referred_columns")
                        }
                        for fk in fks
                    ]

                    tables_data.append({
                        "name": table_name,
                        "rowCount": count_res,
                        "columns": formatted_cols,
                        "foreignKeys": formatted_fks,
                        "sampleData": sample_rows
                    })
        finally:
            engine.dispose()

        return {
            "type": db_type,
            "database": Path(sqlite_path or settings.DEFAULT_SQLITE_PATH).name if db_type == "sqlite" else mysql_db,
            "tables": tables_data
        }

    @staticmethod
    def execute_mongo_query(
        query: str,
        mongo_uri: Optional[str],
        mongo_db_name: Optional[str],
        read_only: bool = True,
    ) -> Dict[str, Any]:
        """Safely executes a JSON-formatted MongoDB read query (find/aggregate/count)."""
        if not mongo_uri or not mongo_db_name:
            raise ValueError("MongoDB URI and DB Name required")

        try:
            spec = json.loads(query)
        except json.JSONDecodeError as exc:
            raise ValueError(
                f"Invalid MongoDB JSON query: {exc}. Expected JSON with collection and operation."
            )

        _validate_mongo_spec(spec, read_only=read_only)

        collection_name = spec["collection"]
        operation = str(spec.get("operation", "find")).lower()
        client = DatabaseManager._get_mongo_client(mongo_uri)
        try:
            col = client[mongo_db_name][collection_name]

            if operation == "count":
                flt = spec.get("filter") or {}
                total = col.count_documents(flt)
                return {
                    "columns": ["count"],
                    "rows": [[total]],
                    "rowCount": 1
                }

            if operation == "aggregate":
                pipeline = spec.get("pipeline") or []
                if not isinstance(pipeline, list):
                    raise ValueError("MongoDB 'pipeline' must be a JSON array.")
                docs = list(col.aggregate(pipeline, maxTimeMS=10000))
            else:
                flt = spec.get("filter") or {}
                projection = spec.get("projection")
                if projection is None:
                    projection = {"_id": 0}
                cursor = col.find(flt, projection)
                sort_spec = spec.get("sort")
                if isinstance(sort_spec, dict) and sort_spec:
                    cursor = cursor.sort(list(sort_spec.items()))
                elif isinstance(sort_spec, list) and sort_spec:
                    cursor = cursor.sort([tuple(item) for item in sort_spec])
                limit_val = spec.get("limit", 100)
                try:
                    limit_int = max(1, min(int(limit_val), 500))
                except (TypeError, ValueError):
                    limit_int = 100
                docs = list(cursor.limit(limit_int))

            if not docs:
                return {"columns": [], "rows": [], "rowCount": 0}

            columns: List[str] = []
            for doc in docs:
                for key in doc.keys():
                    if key not in columns:
                        columns.append(str(key))

            rows = [[_flatten_cell(doc.get(c)) for c in columns] for doc in docs]
            return {
                "columns": columns,
                "rows": rows,
                "rowCount": len(rows)
            }
        finally:
            client.close()

    @staticmethod
    def execute_raw_query(
        query: str,
        db_type: str = "sqlite",
        sqlite_path: Optional[str] = None,
        mysql_host: Optional[str] = None,
        mysql_user: Optional[str] = None,
        mysql_password: Optional[str] = None,
        mysql_db: Optional[str] = None,
        mysql_port: int = 3306,
        mongo_uri: Optional[str] = None,
        mongo_db_name: Optional[str] = None,
        read_only: bool = True
    ) -> Dict[str, Any]:
        """Executes a SQL/MongoDB query after the API security layer has validated it."""
        if db_type == "mongodb":
            return DatabaseManager.execute_mongo_query(
                query=query,
                mongo_uri=mongo_uri,
                mongo_db_name=mongo_db_name,
                read_only=read_only
            )

        if db_type == "sqlite":
            engine = DatabaseManager._sqlite_engine(sqlite_path, read_only=False)
        elif db_type == "mysql":
            engine = DatabaseManager._mysql_engine(
                mysql_host, mysql_user, mysql_password, mysql_db, mysql_port
            )
        else:
            raise ValueError(f"Unsupported SQL DB type: {db_type}")

        try:
            with engine.connect() as conn:
                result = conn.execute(text(query))
                if result.returns_rows:
                    columns = list(result.keys())
                    rows = [list(row) for row in result.fetchall()]
                    return {
                        "columns": columns,
                        "rows": rows,
                        "rowCount": len(rows)
                    }
                conn.commit()
                return {
                    "columns": [],
                    "rows": [],
                    "rowCount": result.rowcount,
                    "message": "Query executed successfully."
                }
        finally:
            engine.dispose()
