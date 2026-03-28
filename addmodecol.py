import sqlite3
import os

# Path to your database
base_dir = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(os.path.dirname(base_dir), 'data', 'society.db')


def upgrade_database():
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()

        # Add the 'mode' column to the ledger table
        cursor.execute("ALTER TABLE ledger ADD COLUMN mode TEXT DEFAULT 'CASH'")

        conn.commit()
        print("Successfully added 'mode' column to the ledger table!")
    except sqlite3.OperationalError as e:
        if "duplicate column name" in str(e):
            print("The 'mode' column already exists.")
        else:
            print(f"Error: {e}")
    finally:
        conn.close()


if __name__ == "__main__":
    upgrade_database()