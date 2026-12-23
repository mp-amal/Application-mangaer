import sqlite3
from pathlib import Path

#DB_PATH = Path(__file__).resolve().parent / "phd_applications.db"
DB_PATH = "postgresql://neondb_owner:npg_G6TxdBU1KoyJ@ep-quiet-math-botkem9b-pooler.c-11.us-east-2.aws.neon.tech/neondb?sslmode=require&channel_binding=require"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        '''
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
        '''
    )

    cur.execute(
        '''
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
        '''
    )

    # Tidy old data: fix a historical typo in the status name.
    cur.execute("UPDATE applications SET status = 'Submitted' WHERE status = 'Submited'")

    conn.commit()
    conn.close()


def set_status(app_id, status):
    conn = get_connection()
    conn.execute(
        "UPDATE applications SET status = ?, updated_at = CURRENT_TIMESTAMP WHERE id = ?",
        (status, int(app_id)),
    )
    conn.commit()
    conn.close()


def create_application(data):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute(
        '''
        INSERT INTO applications (
            university, department, program, country, supervisor_name, supervisor_email,
            portal_link, deadline, fee, fee_paid, status, priority,
            contacted_supervisor, notes, updated_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        ''',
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
        ),
    )
    app_id = cur.lastrowid
    conn.commit()
    conn.close()
    return app_id


def get_all_applications():
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM applications ORDER BY COALESCE(deadline, '9999-12-31'), university"
    ).fetchall()
    conn.close()
    return rows


def get_application(app_id):
    conn = get_connection()
    row = conn.execute("SELECT * FROM applications WHERE id = ?", (app_id,)).fetchone()
    conn.close()
    return row


def update_application(app_id, data):
    conn = get_connection()
    conn.execute(
        '''
        UPDATE applications
        SET university = ?, department = ?, program = ?, country = ?, supervisor_name = ?,
            supervisor_email = ?, portal_link = ?, deadline = ?, fee = ?, fee_paid = ?,
            status = ?, priority = ?, contacted_supervisor = ?, notes = ?,
            updated_at = CURRENT_TIMESTAMP
        WHERE id = ?
        ''',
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
    conn.close()


def upsert_document(application_id, document_name, required, ready, file_path, notes):
    conn = get_connection()
    conn.execute(
        '''
        INSERT INTO documents (application_id, document_name, required, ready, file_path, notes)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT(application_id, document_name)
        DO UPDATE SET
            required = excluded.required,
            ready = excluded.ready,
            file_path = excluded.file_path,
            notes = excluded.notes
        ''',
        (application_id, document_name, int(required), int(ready), file_path, notes),
    )
    conn.commit()
    conn.close()


def get_documents_for_application(application_id):
    conn = get_connection()
    rows = conn.execute(
        "SELECT * FROM documents WHERE application_id = ? ORDER BY document_name",
        (application_id,),
    ).fetchall()
    conn.close()
    return rows



def delete_application(app_id: int):
    """Deletes one application and its associated document checklist rows."""
    conn = sqlite3.connect(DB_PATH)  # use your existing DB_PATH / connection helper
    try:
        conn.execute("DELETE FROM documents WHERE application_id = ?", (app_id,))
        conn.execute("DELETE FROM applications WHERE id = ?", (app_id,))
        conn.commit()
    finally:
        conn.close()


def delete_all_applications():
    """Wipes every application and document row. Used for a full reset."""
    conn = sqlite3.connect(DB_PATH)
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
    """Returns [(column_name, column_type), ...] for the given table."""
    conn = sqlite3.connect(DB_PATH)
    try:
        cursor = conn.execute(f"PRAGMA table_info({table_name})")
        return [(row[1], row[2]) for row in cursor.fetchall()]
    finally:
        conn.close()


def add_column(column_name: str, column_type: str = "TEXT", table_name: str = "applications"):
    """Adds a new column. column_type: TEXT, INTEGER, REAL, or NUMERIC."""
    safe_name = column_name.strip()
    conn = sqlite3.connect(DB_PATH)
    try:
        conn.execute(f'ALTER TABLE {table_name} ADD COLUMN "{safe_name}" {column_type}')
        conn.commit()
    finally:
        conn.close()


def drop_column(column_name: str, table_name: str = "applications"):
    """
    Removes a column. Uses native DROP COLUMN (SQLite >= 3.35); falls back
    to rebuilding the table without that column on older SQLite versions.
    The fallback does not preserve indexes/constraints — back up first.
    """
    safe_name = column_name.strip()
    conn = sqlite3.connect(DB_PATH)
    try:
        try:
            conn.execute(f'ALTER TABLE {table_name} DROP COLUMN "{safe_name}"')
            conn.commit()
        except sqlite3.OperationalError:
            remaining = [c for c, _ in get_table_columns_with_types(table_name) if c != safe_name]
            cols_csv = ", ".join(f'"{c}"' for c in remaining)
            conn.execute(f'CREATE TABLE "{table_name}_tmp" AS SELECT {cols_csv} FROM {table_name}')
            conn.execute(f"DROP TABLE {table_name}")
            conn.execute(f"ALTER TABLE {table_name}_tmp RENAME TO {table_name}")
            conn.commit()
    finally:
        conn.close()