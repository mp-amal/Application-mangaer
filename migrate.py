import sqlite3
import psycopg2
from psycopg2 import sql
from getpass import getpass

# Old SQLite database
sqlite_conn = sqlite3.connect("phd_applications.db")
sqlite_cursor = sqlite_conn.cursor()

# Neon connection
DATABASE_URL = getpass("Enter Neon connection string: ")

pg_conn = psycopg2.connect(DATABASE_URL)
pg_cursor = pg_conn.cursor()

# Get all tables
sqlite_cursor.execute("""
    SELECT name FROM sqlite_master
    WHERE type='table'
    AND name NOT LIKE 'sqlite_%'
""")

tables = sqlite_cursor.fetchall()

type_map = {
    "INTEGER": "BIGINT",
    "TEXT": "TEXT",
    "REAL": "DOUBLE PRECISION",
    "BLOB": "BYTEA",
    "NUMERIC": "NUMERIC"
}

try:
    for (table,) in tables:

        print(f"Migrating {table}...")

        sqlite_cursor.execute(
            'PRAGMA table_info("' +
            table.replace('"', '""') + '")'
        )
        columns = sqlite_cursor.fetchall()

        definitions = []

        for col in columns:
            name = col[1]
            dtype = type_map.get(
                col[2].upper(), "TEXT"
            )

            definitions.append(
                sql.SQL("{} {}").format(
                    sql.Identifier(name),
                    sql.SQL(dtype)
                )
            )

        pg_cursor.execute(
            sql.SQL("CREATE TABLE {} ({})").format(
                sql.Identifier(table),
                sql.SQL(", ").join(definitions)
            )
        )

        sqlite_cursor.execute(
            'SELECT * FROM "' +
            table.replace('"', '""') + '"'
        )
        rows = sqlite_cursor.fetchall()

        if rows:
            query = sql.SQL(
                "INSERT INTO {} VALUES ({})"
            ).format(
                sql.Identifier(table),
                sql.SQL(", ").join(
                    sql.Placeholder() for _ in columns
                )
            )

            pg_cursor.executemany(query, rows)

        print(f"{table}: {len(rows)} rows copied")

    pg_conn.commit()
    print("Migration successful!")

except Exception as e:
    pg_conn.rollback()
    print("Migration failed:", e)

finally:
    sqlite_conn.close()
    pg_cursor.close()
    pg_conn.close()




