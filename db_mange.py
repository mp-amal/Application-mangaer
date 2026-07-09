import sqlite3

# 1. Connect to your database file
# Replace 'phd_manager.db' with the actual name/path of your db file if it's different
DB_FILE = "/home/dataarchive/Documents/phd_manager/phd_applications.db" 

try:
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()
    
    # 2. Add the new column for raw date and time
    # We use DATETIME as the column type
    cursor.execute("ALTER TABLE applications ADD COLUMN deadline_dt DATETIME;")
    
    # Commit the changes
    conn.commit()
    print("Successfully added 'deadline_dt' column to the database!")

except sqlite3.OperationalError as e:
    if "duplicate column name" in str(e).lower():
        print("The column 'deadline_dt' already exists!")
    else:
        print(f"Operational Error: {e}")
except Exception as e:
    print(f"An error occurred: {e}")
finally:
    if conn:
        conn.close()