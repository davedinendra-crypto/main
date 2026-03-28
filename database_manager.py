import sqlite3
import hashlib

class DatabaseManager:
    def __init__(self):
        self.conn = sqlite3.connect("society_data.db")
        self.create_tables()
        self.setup_chart_of_accounts(self.conn)

    def create_tables(self):
        cursor = self.conn.cursor()

        # Members Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS members (
                member_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                relation_name TEXT, gender TEXT, address TEXT, mobile TEXT,
                join_date TEXT, shares REAL DEFAULT 0.0,
                shares_balance REAL DEFAULT 0.0,
                subscription_balance REAL DEFAULT 0.0,
                nominee TEXT, status TEXT DEFAULT 'Active'
            )
        """)

        # Loans Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS loans (
                loan_id INTEGER PRIMARY KEY AUTOINCREMENT,
                member_id INTEGER, principal REAL, balance REAL,
                interest_rate REAL, penal_rate REAL DEFAULT 0.0,
                start_date TEXT, status TEXT DEFAULT 'Active',
                last_payment_date TEXT,
                FOREIGN KEY (member_id) REFERENCES members(member_id)
            )
        """)

        # Ledger Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS ledger (
                transaction_id INTEGER PRIMARY KEY AUTOINCREMENT,
                date TEXT, description TEXT, type TEXT, amount REAL,
                mode TEXT, account_head TEXT, member_id INTEGER,
                FOREIGN KEY (member_id) REFERENCES members(member_id)
            )
        """)

        # Users Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE,
                password TEXT,
                role TEXT DEFAULT 'Operator',
                must_change_pwd INTEGER DEFAULT 0,
                recovery_q TEXT, recovery_a TEXT
            )
        """)

        # Audit Logs
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS audit_logs (
                log_id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                username TEXT, action TEXT, details TEXT
            )
        """)

        # System Settings
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS system_settings (
                setting_key TEXT PRIMARY KEY,
                setting_value TEXT
            )
        """)

        # Safety Lock Table
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS system_locks (
                process_name TEXT PRIMARY KEY,
                is_locked INTEGER DEFAULT 0,
                last_run_year INTEGER
            )
        """)

        # Default Admin check
        cursor.execute("SELECT COUNT(*) FROM users WHERE username='admin'")
        if cursor.fetchone()[0] == 0:
            admin_pwd = hashlib.sha256("admin123".encode()).hexdigest()
            cursor.execute("INSERT INTO users (username, password, role) VALUES ('admin', ?, 'Admin')", (admin_pwd,))

        self.conn.commit()

    def setup_chart_of_accounts(self, db_connection):
        cursor = db_connection.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS account_heads (
                head_id INTEGER PRIMARY KEY AUTOINCREMENT,
                head_name_en TEXT UNIQUE NOT NULL,
                head_name_hi TEXT,
                category TEXT NOT NULL
            )
        """)

        standard_heads = [
            ("Loan Interest Received", "ऋण पर प्राप्त ब्याज", "Income"),
            ("Loan Registration Fees", "ऋण रजिस्ट्रेशन शुल्क प्राप्त", "Income"),
            ("Fixed Deposit Interest Received", "सावधि पर ब्याज प्राप्त", "Income"),
            ("Savings Account Interest Received", "एस बी अकाउन्ट पर प्राप्त ब्याज", "Income"),
            ("IT Refund Interest", "आयकर रिफण्ड ब्याज प्राप्त", "Income"),
            ("Admission Fees", "प्रवेश शुल्क", "Income"),
            ("Misc. Income", "विविध आय", "Income"),
            ("Office Rent", "ऑफिस किराया का भुगतान", "Expense"),
            ("Misc. Expenses", "विविध व्यय", "Expense"),
            ("Stationery Expenses", "लेखन सामग्री", "Expense"),
            ("OD Account Interest Paid", "ओ.डी. खाता पर ब्याज भुगतान", "Expense"),
            ("Bank Charges", "बैंक व्यय", "Expense"),
            ("Depreciation", "स्थाई सम्पत्ति पर घीसाई", "Expense"),
            ("Interest on Member Subscription", "अनिवार्य अमानत राशि पर ब्याज", "Expense"),
            ("Loan Bad Debt Provision", "ऋण बट्टा खाता प्रावधान", "Expense"),
            ("Interest Bad Debt Provision", "ऋण ब्याज बट्टा खाता प्रावधान", "Expense"),
            ("General Body Meeting Provision", "साधारण सभा व्यय प्रावधान", "Expense"),
            ("Honorarium Provision", "मानदेय व्यय प्रावधान", "Expense"),
            ("Audit Fee Provision", "ऑडिट फीस प्रावधान", "Expense"),
            ("IT Consultation Provision", "आयकर परामर्श शुल्क प्रावधान", "Expense"),
            ("Staff Salary/Honorarium", "मानदेय व्यय", "Expense"),
            ("P&L Account", "लाभ-हानि खाता (शुद्ध लाभ)", "Liability"),
            ("Member Shares", "हिस्सा राशि", "Liability"),
            ("Compulsory Deposit (Subscription)", "अनिवार्य अमानत जमा", "Liability"),
            ("Statutory Reserve Fund", "सुरक्षित कोष", "Liability"),
            ("Cooperative Education Fund", "सहकारी शिक्षा कोष", "Liability"),
            ("Dividend Equalization Fund", "लाभांश समानीकरण कोष", "Liability"),
            ("Dividend Fund", "लाभांश कोष", "Liability"),
            ("Common Good Fund", "सामान्य लाभ कोष", "Liability"),
            ("Overdraft (OD) Account", "ओ.डी. खाता", "Liability"),
            ("Cash in Hand", "रोकड पोते", "Asset"),
            ("BCCB Savings Account", "बचत खाता (BCCB)", "Asset"),
            ("SBI Savings Account", "बचत खाता (SBI)", "Asset"),
            ("Loans to Members", "सदस्यों को ऋण", "Asset"),
            ("Fixed Assets", "स्थाई सम्पत्ति", "Asset"),
            ("Computers & Laptops", "कंप्यूटर और लैपटॉप", "Asset"),
            ("Furniture & Fixtures", "फर्नीचर और फिक्स्चर", "Asset"),
            ("Office Equipment", "कार्यालय उपकरण", "Asset"),
            ("TDS Receivable", "आयकर कटौती (TDS)", "Asset"),
            ("Interest Accrued", "अर्जित ब्याज", "Asset")
        ]

        cursor.executemany("INSERT OR IGNORE INTO account_heads (head_name_en, head_name_hi, category) VALUES (?, ?, ?)", standard_heads)
        db_connection.commit()