# import sqlite3
# from pathlib import Path

# #DB_PATH = Path(__file__).resolve().parent / "phd_applications.db"
# DB_PATH = "postgresql://neondb_owner:npg_G6TxdBU1KoyJ@ep-quiet-math-botkem9b-pooler.c-11.us-east-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require"


# def get_connection():
#     conn = sqlite3.connect(DB_PATH)
#     conn.row_factory = sqlite3.Row
#     return conn


# def init_db():
#     conn = get_connection()
#     cur = conn.cursor()

#     cur.execute(
#         '''
#         CREATE TABLE IF NOT EXISTS applications (
#             id INTEGER PRIMARY KEY AUTOINCREMENT,
#             university TEXT NOT NULL,
#             department TEXT,
#             program TEXT NOT NULL,
#             country TEXT,
#             supervisor_name TEXT,
#             supervisor_email TEXT,
#             portal_link TEXT,
#             deadline TEXT,
#             fee REAL DEFAULT 0,
#             fee_paid INTEGER DEFAULT 0,
#             status TEXT DEFAULT 'Preparing',
#             priority TEXT DEFAULT 'Medium',
#             contacted_supervisor INTEGER DEFAULT 0,
#             notes TEXT,
#             created_at TEXT DEFAULT CURRENT_TIMESTAMP,
#             updated_at TEXT DEFAULT CURRENT_TIMESTAMP
#         )
#         '''
#     )

#     cur.execute(
#         '''
#         CREATE TABLE IF NOT EXISTS documents (
#             id INTEGER PRIMARY KEY AUTOINCREMENT,
#             application_id INTEGER NOT NULL,
#             document_name TEXT NOT NULL,
#             required INTEGER DEFAULT 1,
#             ready INTEGER DEFAULT 0,
#             file_path TEXT,
#             notes TEXT,
#             UNIQUE(application_id, document_name),
#             FOREIGN KEY(application_id) REFERENCES applications(id) ON DELETE CASCADE
#         )
#         '''
#     )

#     # Tidy old data: fix a historical typo in the status name.
#     cur.execute("UPDATE applications SET status = 'Submitted' WHERE status = 'Submited'")

#     conn.commit()
#     conn.close()


# def set_status(app_id, status):
#     conn = get_connection()
#     conn.execute(
#         "UPDATE applications SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
#         (status, int(app_id)),
#     )
#     conn.commit()
#     conn.close()


# def create_application(data):
#     conn = get_connection()
#     cur = conn.cursor()
#     cur.execute(
#         '''
#         INSERT INTO applications (
#             university, department, program, country, supervisor_name, supervisor_email,
#             portal_link, deadline, fee, fee_paid, status, priority,
#             contacted_supervisor, notes, updated_at
#         )
#         VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
#         ''',
#         (
#             data["university"],
#             data["department"],
#             data["program"],
#             data["country"],
#             data["supervisor_name"],
#             data["supervisor_email"],
#             data["portal_link"],
#             data["deadline"],
#             data["fee"],
#             int(data["fee_paid"]),
#             data["status"],
#             data["priority"],
#             int(data["contacted_supervisor"]),
#             data["notes"],
#         ),
#     )
#     app_id = cur.lastrowid
#     conn.commit()
#     conn.close()
#     return app_id


# def get_all_applications():
#     conn = get_connection()
#     rows = conn.execute(
#         "SELECT * FROM applications ORDER BY COALESCE(deadline, '9999-12-31'), university"
#     ).fetchall()
#     conn.close()
#     return rows


# def get_application(app_id):
#     conn = get_connection()
#     row = conn.execute("SELECT * FROM applications WHERE id = ?", (app_id,)).fetchone()
#     conn.close()
#     return row


# def update_application(app_id, data):
#     conn = get_connection()
#     conn.execute(
#         '''
#         UPDATE applications
#         SET university = ?, department = ?, program = ?, country = ?, supervisor_name = ?,
#             supervisor_email = ?, portal_link = ?, deadline = ?, fee = ?, fee_paid = ?,
#             status = ?, priority = ?, contacted_supervisor = ?, notes = ?,
#             updated_at = CURRENT_TIMESTAMP
#         WHERE id = ?
#         ''',
#         (
#             data["university"],
#             data["department"],
#             data["program"],
#             data["country"],
#             data["supervisor_name"],
#             data["supervisor_email"],
#             data["portal_link"],
#             data["deadline"],
#             data["fee"],
#             int(data["fee_paid"]),
#             data["status"],
#             data["priority"],
#             int(data["contacted_supervisor"]),
#             data["notes"],
#             app_id,
#         ),
#     )
#     conn.commit()
#     conn.close()


# def upsert_document(application_id, document_name, required, ready, file_path, notes):
#     conn = get_connection()
#     conn.execute(
#         '''
#         INSERT INTO documents (application_id, document_name, required, ready, file_path, notes)
#         VALUES (?, ?, ?, ?, ?, ?)
#         ON CONFLICT(application_id, document_name)
#         DO UPDATE SET
#             required = excluded.required,
#             ready = excluded.ready,
#             file_path = excluded.file_path,
#             notes = excluded.notes
#         ''',
#         (application_id, document_name, int(required), int(ready), file_path, notes),
#     )
#     conn.commit()
#     conn.close()


# def get_documents_for_application(application_id):
#     conn = get_connection()
#     rows = conn.execute(
#         "SELECT * FROM documents WHERE application_id = ? ORDER BY document_name",
#         (application_id,),
#     ).fetchall()
#     conn.close()
#     return rows



# def delete_application(app_id: int):
#     """Deletes one application and its associated document checklist rows."""
#     conn = sqlite3.connect(DB_PATH)  # use your existing DB_PATH / connection helper
#     try:
#         conn.execute("DELETE FROM documents WHERE application_id = ?", (app_id,))
#         conn.execute("DELETE FROM applications WHERE id = ?", (app_id,))
#         conn.commit()
#     finally:
#         conn.close()


# def delete_all_applications():
#     """Wipes every application and document row. Used for a full reset."""
#     conn = sqlite3.connect(DB_PATH)
#     try:
#         conn.execute("DELETE FROM documents")
#         conn.execute("DELETE FROM applications")
#         conn.commit()
#     finally:
#         conn.close()



# PROTECTED_COLUMNS = {
#     "id", "university", "department", "program", "country",
#     "supervisor_name", "supervisor_email", "portal_link", "deadline",
#     "fee", "fee_paid", "status", "priority", "contacted_supervisor", "notes",
# }


# def get_table_columns_with_types(table_name: str = "applications"):
#     """Returns [(column_name, column_type), ...] for the given table."""
#     conn = sqlite3.connect(DB_PATH)
#     try:
#         cursor = conn.execute(f"PRAGMA table_info({table_name})")
#         return [(row[1], row[2]) for row in cursor.fetchall()]
#     finally:
#         conn.close()


# def add_column(column_name: str, column_type: str = "TEXT", table_name: str = "applications"):
#     """Adds a new column. column_type: TEXT, INTEGER, REAL, or NUMERIC."""
#     safe_name = column_name.strip()
#     conn = sqlite3.connect(DB_PATH)
#     try:
#         conn.execute(f'ALTER TABLE {table_name} ADD COLUMN "{safe_name}" {column_type}')
#         conn.commit()
#     finally:
#         conn.close()


# def drop_column(column_name: str, table_name: str = "applications"):
#     """
#     Removes a column. Uses native DROP COLUMN (SQLite >= 3.35); falls back
#     to rebuilding the table without that column on older SQLite versions.
#     The fallback does not preserve indexes/constraints — back up first.
#     """
#     safe_name = column_name.strip()
#     conn = sqlite3.connect(DB_PATH)
#     try:
#         try:
#             conn.execute(f'ALTER TABLE {table_name} DROP COLUMN "{safe_name}"')
#             conn.commit()
#         except sqlite3.OperationalError:
#             remaining = [c for c, _ in get_table_columns_with_types(table_name) if c != safe_name]
#             cols_csv = ", ".join(f'"{c}"' for c in remaining)
#             conn.execute(f'CREATE TABLE "{table_name}_tmp" AS SELECT {cols_csv} FROM {table_name}')
#             conn.execute(f"DROP TABLE {table_name}")
#             conn.execute(f"ALTER TABLE {table_name}_tmp RENAME TO {table_name}")
#             conn.commit()
#     finally:
#         conn.close()


import os
import re
import sqlite3
from pathlib import Path

try:
    import psycopg2
    from psycopg2.extras import RealDictCursor
except ImportError:  # Allows local SQLite fallback if psycopg2 isn't installed
    psycopg2 = None
    RealDictCursor = None

try:
    import streamlit as st
except ImportError:
    st = None

SQLITE_PATH = Path(__file__).resolve().parent / "phd_applications.db"
_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _get_database_url() -> str | None:
    if st is not None:
        try:
            url = st.secrets.get("DATABASE_URL")
            if url:
                return str(url)
        except Exception:
            pass
    env_url = os.getenv("DATABASE_URL")
    return env_url.strip() if env_url else None


def _is_postgres() -> bool:
    url = _get_database_url()
    return bool(url and url.startswith(("postgres://", "postgresql://")))


def _validate_identifier(name: str, label: str = "identifier") -> str:
    cleaned = name.strip()
    if not _IDENT_RE.match(cleaned):
        raise ValueError(f"Invalid SQL {label}: {name!r}")
    return cleaned


class _CursorAdapter:
    def __init__(self, cursor, is_pg: bool):
        self._cur = cursor
        self._is_pg = is_pg

    def execute(self, sql: str, params=()):
        query = sql.replace("?", "%s") if self._is_pg else sql
        self._cur.execute(query, params)
        return self

    def fetchone(self):
        return self._cur.fetchone()

    def fetchall(self):
        return self._cur.fetchall()

    @property
    def lastrowid(self):
        return getattr(self._cur, "lastrowid", None)


class _ConnAdapter:
    def __init__(self, conn, is_pg: bool):
        self._conn = conn
        self.is_pg = is_pg

    def cursor(self):
        if self.is_pg:
            return _CursorAdapter(self._conn.cursor(cursor_factory=RealDictCursor), True)
        return _CursorAdapter(self._conn.cursor(), False)

    def execute(self, sql: str, params=()):
        cur = self.cursor()
        cur.execute(sql, params)
        return cur

    def commit(self):
        self._conn.commit()

    def rollback(self):
        self._conn.rollback()

    def close(self):
        self._conn.close()


def get_connection() -> _ConnAdapter:
    db_url = _get_database_url()
    if db_url and db_url.startswith(("postgres://", "postgresql://")):
        if psycopg2 is None:
            raise RuntimeError("psycopg2-binary is required for Neon PostgreSQL connections.")
        conn = psycopg2.connect(db_url)
        return _ConnAdapter(conn, True)

    conn = sqlite3.connect(SQLITE_PATH)
    conn.row_factory = sqlite3.Row
    return _ConnAdapter(conn, False)


def init_db():
    conn = get_connection()
    try:
        cur = conn.cursor()
        if conn.is_pg:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS applications (
                    id SERIAL PRIMARY KEY,
                    university TEXT NOT NULL,
                    department TEXT,
                    program TEXT NOT NULL,
                    country TEXT,
                    supervisor_name TEXT,
                    supervisor_email TEXT,
                    portal_link TEXT,
                    deadline TEXT,
                    fee DOUBLE PRECISION DEFAULT 0,
                    fee_paid INTEGER DEFAULT 0,
                    status TEXT DEFAULT 'Preparing',
                    priority TEXT DEFAULT 'Medium',
                    contacted_supervisor INTEGER DEFAULT 0,
                    notes TEXT,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS documents (
                    id SERIAL PRIMARY KEY,
                    application_id INTEGER NOT NULL REFERENCES applications(id) ON DELETE CASCADE,
                    document_name TEXT NOT NULL,
                    required INTEGER DEFAULT 1,
                    ready INTEGER DEFAULT 0,
                    file_path TEXT,
                    notes TEXT,
                    UNIQUE(application_id, document_name)
                )
                """
            )
            cur.execute(
                "UPDATE applications SET status = 'Submitted' WHERE status = 'Submited'"
            )
        else:
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS applications (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    university TEXT NOT NULL,
                    department TEXT,
                    program TEXT NOT NULL,
                    country TEXT,
                    supervisor_name TEXT,
                    supervisor_email TEXT,
                    portal_link TEXT,
                    deadline TEXT,
                    fee REAL DEFAULT 0,
                    fee_paid INTEGER DEFAULT 0,
                    status TEXT DEFAULT 'Preparing',
                    priority TEXT DEFAULT 'Medium',
                    contacted_supervisor INTEGER DEFAULT 0,
                    notes TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            cur.execute(
                """
                CREATE TABLE IF NOT EXISTS documents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    application_id INTEGER NOT NULL,
                    document_name TEXT NOT NULL,
                    required INTEGER DEFAULT 1,
                    ready INTEGER DEFAULT 0,
                    file_path TEXT,
                    notes TEXT,
                    UNIQUE(application_id, document_name),
                    FOREIGN KEY(application_id) REFERENCES applications(id) ON DELETE CASCADE
                )
                """
            )
            cur.execute(
                "UPDATE applications SET status = 'Submitted' WHERE status = 'Submited'"
            )
        conn.commit()
    finally:
        conn.close()


def set_status(app_id, status):
    conn = get_connection()
    try:
        conn.execute(
            "UPDATE applications SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
            (status, int(app_id)),
        )
        conn.commit()
    finally:
        conn.close()


def create_application(data):
    conn = get_connection()
    try:
        cur = conn.cursor()
        params = (
            data["university"],
            data["department"],
            data["program"],
            data["country"],
            data["supervisor_name"],
            data["supervisor_email"],
            data["portal_link"],
            data["deadline"],
            data["fee"],
            int(data["fee_paid"]),
            data["status"],
            data["priority"],
            int(data["contacted_supervisor"]),
            data["notes"],
        )
        if conn.is_pg:
            cur.execute(
                """
                INSERT INTO applications (
                    university, department, program, country, supervisor_name, supervisor_email,
                    portal_link, deadline, fee, fee_paid, status, priority,
                    contacted_supervisor, notes, updated_at
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, CURRENT_TIMESTAMP)
                RETURNING id
                """,
                params,
            )
            row = cur.fetchone()
            app_id = row["id"] if row else None
        else:
            cur.execute(
                """
                INSERT INTO applications (
                    university, department, program, country, supervisor_name, supervisor_email,
                    portal_link, deadline, fee, fee_paid, status, priority,
                    contacted_supervisor, notes, updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                """,
                params,
            )
            app_id = cur.lastrowid
        conn.commit()
        return app_id
    finally:
        conn.close()


def get_all_applications():
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM applications ORDER BY COALESCE(deadline, '9999-12-31'), university"
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def get_application(app_id):
    conn = get_connection()
    try:
        row = conn.execute("SELECT * FROM applications WHERE id = ?", (app_id,)).fetchone()
        return dict(row) if row is not None else None
    finally:
        conn.close()


def update_application(app_id, data):
    conn = get_connection()
    try:
        conn.execute(
            """
            UPDATE applications
            SET university = ?, department = ?, program = ?, country = ?, supervisor_name = ?,
                supervisor_email = ?, portal_link = ?, deadline = ?, fee = ?, fee_paid = ?,
                status = ?, priority = ?, contacted_supervisor = ?, notes = ?,
                updated_at = CURRENT_TIMESTAMP
            WHERE id = ?
            """,
            (
                data["university"],
                data["department"],
                data["program"],
                data["country"],
                data["supervisor_name"],
                data["supervisor_email"],
                data["portal_link"],
                data["deadline"],
                data["fee"],
                int(data["fee_paid"]),
                data["status"],
                data["priority"],
                int(data["contacted_supervisor"]),
                data["notes"],
                app_id,
            ),
        )
        conn.commit()
    finally:
        conn.close()


def upsert_document(application_id, document_name, required, ready, file_path, notes):
    conn = get_connection()
    try:
        conn.execute(
            """
            INSERT INTO documents (application_id, document_name, required, ready, file_path, notes)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(application_id, document_name)
            DO UPDATE SET
                required = EXCLUDED.required,
                ready = EXCLUDED.ready,
                file_path = EXCLUDED.file_path,
                notes = EXCLUDED.notes
            """,
            (application_id, document_name, int(required), int(ready), file_path, notes),
        )
        conn.commit()
    finally:
        conn.close()


def get_documents_for_application(application_id):
    conn = get_connection()
    try:
        rows = conn.execute(
            "SELECT * FROM documents WHERE application_id = ? ORDER BY document_name",
            (application_id,),
        ).fetchall()
        return [dict(r) for r in rows]
    finally:
        conn.close()


def delete_application(app_id: int):
    conn = get_connection()
    try:
        conn.execute("DELETE FROM documents WHERE application_id = ?", (app_id,))
        conn.execute("DELETE FROM applications WHERE id = ?", (app_id,))
        conn.commit()
    finally:
        conn.close()


def delete_all_applications():
    conn = get_connection()
    try:
        conn.execute("DELETE FROM documents")
        conn.execute("DELETE FROM applications")
        conn.commit()
    finally:
        conn.close()


PROTECTED_COLUMNS = {
    "id", "university", "department", "program", "country",
    "supervisor_name", "supervisor_email", "portal_link", "deadline",
    "fee", "fee_paid", "status", "priority", "contacted_supervisor", "notes",
}


def get_table_columns_with_types(table_name: str = "applications"):
    safe_table = _validate_identifier(table_name, "table name")
    conn = get_connection()
    try:
        if conn.is_pg:
            rows = conn.execute(
                """
                SELECT column_name, data_type
                FROM information_schema.columns
                WHERE table_schema = 'public' AND table_name = ?
                ORDER BY ordinal_position
                """,
                (safe_table,),
            ).fetchall()
            return [(r["column_name"], r["data_type"]) for r in rows]
        rows = conn.execute(f"PRAGMA table_info({safe_table})").fetchall()
        return [(r["name"], r["type"]) for r in rows]
    finally:
        conn.close()


def add_column(column_name: str, column_type: str = "TEXT", table_name: str = "applications"):
    safe_table = _validate_identifier(table_name, "table name")
    safe_col = _validate_identifier(column_name, "column name")
    conn = get_connection()
    try:
        pg_type = "DOUBLE PRECISION" if (conn.is_pg and column_type.upper() == "REAL") else column_type
        conn.execute(f'ALTER TABLE {safe_table} ADD COLUMN "{safe_col}" {pg_type}')
        conn.commit()
    finally:
        conn.close()


def drop_column(column_name: str, table_name: str = "applications"):
    safe_table = _validate_identifier(table_name, "table name")
    safe_col = _validate_identifier(column_name, "column name")
    conn = get_connection()
    try:
        conn.execute(f'ALTER TABLE {safe_table} DROP COLUMN "{safe_col}"')
        conn.commit()
    finally:
        conn.close()