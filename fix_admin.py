import sqlite3
import hashlib
import os

# 1. Use an Absolute Path to avoid "No such table" errors
# This points to the exact folder where your script is running
db_path = r"C:\Users\dinen\PycharmProjects\SocietySoftware\src\society_data.db"

if not os.path.exists(db_path):
    print(f"❌ Database not found at: {db_path}")
    print("Please check if your .db file is inside 'src' or a 'data' folder.")
else:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    # 2. Secure Hash for 'admin123'
    hashed_pwd = hashlib.sha256("admin123".encode()).hexdigest()

    try:
        # 3. Create columns if they are missing (Safety Step)
        try:
            cursor.execute("ALTER TABLE users ADD COLUMN role TEXT DEFAULT 'Operator'")
            cursor.execute("ALTER TABLE users ADD COLUMN must_change_pwd INTEGER DEFAULT 0")
        except:
            pass  # Already exist

        # 4. Update or Insert the Admin
        cursor.execute("SELECT * FROM users WHERE username='admin'")
        if cursor.fetchone():
            cursor.execute("""
                UPDATE users 
                SET password = ?, role = 'Admin', must_change_pwd = 0 
                WHERE username = 'admin'
            """, (hashed_pwd,))
            print("✅ Existing 'admin' account updated to secure format.")
        else:
            cursor.execute("""
                INSERT INTO users (username, password, role, must_change_pwd)
                VALUES ('admin', ?, 'Admin', 0)
            """, (hashed_pwd,))
            print("✅ New 'admin' account created.")

        conn.commit()
        print("🚀 Success! You can now login with admin / admin123")

    except Exception as e:
        print(f"❌ Error during update: {e}")
    finally:
        conn.close()