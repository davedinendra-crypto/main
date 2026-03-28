import sqlite3
import os


def setup_fresh_db():
    db_file = "society_data.db"

    # 1. Remove old database if it exists
    if os.path.exists(db_file):
        os.remove(db_file)
        print("Old database removed.")

    conn = sqlite3.connect(db_file)
    cursor = conn.cursor()

    # 2. CREATE TABLES (The Unified Schema)
    print("Creating tables...")

    cursor.execute("""
        CREATE TABLE members (
            member_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            relation_name TEXT,
            gender TEXT,
            address TEXT,
            mobile TEXT,
            phone TEXT,
            join_date TEXT,
            shares REAL DEFAULT 0.0,
            shares_balance REAL DEFAULT 0.0,
            subscription_balance REAL DEFAULT 0.0,
            nominee TEXT,
            status TEXT DEFAULT 'Active'
        )
    """)

    cursor.execute("""
        CREATE TABLE member_bank_details (
            member_id INTEGER PRIMARY KEY,
            bank_name TEXT,
            branch TEXT,
            ifsc_code TEXT,
            account_no TEXT,
            FOREIGN KEY (member_id) REFERENCES members(member_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE loans (
            loan_id INTEGER PRIMARY KEY AUTOINCREMENT,
            member_id INTEGER,
            principal REAL,
            balance REAL,
            interest_rate REAL,
            penal_rate REAL DEFAULT 0.0,
            start_date TEXT,
            status TEXT DEFAULT 'Active',
            FOREIGN KEY (member_id) REFERENCES members(member_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE ledger (
            transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
            date TEXT,
            description TEXT,
            type TEXT,
            amount REAL,
            mode TEXT,
            account_head TEXT,
            member_id INTEGER,
            FOREIGN KEY (member_id) REFERENCES members(member_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'Admin'
        )
    """)

    # 3. INSERT DUMMY DATA
    print("Inserting dummy data...")

    # Insert Members
    members_data = [
        (1, 'Amit Sharma', 'Late R.K. Sharma', 'Male', 'Street 1, Banswara', '9829082937', '2024-02-06', 50, 5000.0,
         200.0, 'Sunita Sharma'),
        (
        2, 'Priya Patel', 'Suresh Patel', 'Female', 'Street 2, Banswara', '9829040765', '2023-09-11', 25, 2500.0, 150.0,
        'Suresh Patel'),
        (3, 'Rajesh Kumar', 'M.L. Kumar', 'Male', 'Street 3, Banswara', '9829011111', '2024-03-20', 10, 1000.0, 50.0,
         'Suman Kumar')
    ]
    cursor.executemany("""INSERT INTO members (member_id, name, relation_name, gender, address, mobile, join_date, shares, shares_balance, subscription_balance, nominee) 
                          VALUES (?,?,?,?,?,?,?,?,?,?,?)""", members_data)

    # Insert Bank Details
    bank_data = [
        (1, 'State Bank of India', 'Banswara Main', 'SBIN0001234', '10002345678'),
        (2, 'Bank of Baroda', 'City Branch', 'BARB0BANSWA', '50009876543')
    ]
    cursor.executemany("INSERT INTO member_bank_details VALUES (?,?,?,?,?)", bank_data)

    # Insert Loans
    loans_data = [
        (1, 1, 50000.0, 45000.0, 9.25, 2.0, '2025-01-15', 'Active'),
        (2, 2, 25000.0, 25000.0, 9.5, 2.0, '2025-02-01', 'Active')
    ]
    cursor.executemany("INSERT INTO loans VALUES (?,?,?,?,?,?,?,?)", loans_data)

    # Insert Ledger Entries (Includes Opening Balance)
    ledger_data = [
        ('2024-04-01', 'Opening Bank Balance', 'CREDIT', 6010.0, 'BANK', 'Opening Balance', None),
        ('2026-02-09', 'Monthly Subscription', 'CREDIT', 500.0, 'CASH', 'Member Subscription', 1),
        ('2026-02-10', 'Office Electricity Bill', 'DEBIT', 1200.0, 'CASH', 'Office Expenses', None)
    ]
    cursor.executemany(
        "INSERT INTO ledger (date, description, type, amount, mode, account_head, member_id) VALUES (?,?,?,?,?,?,?)",
        ledger_data)

    # Insert Admin User
    cursor.execute("INSERT INTO users (username, password, role) VALUES ('admin', 'admin123', 'Admin')")

    conn.commit()
    conn.close()
    print("Database Reset & Import Complete! You can now run main_app.py.")


if __name__ == "__main__":
    setup_fresh_db()