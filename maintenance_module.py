import os
import shutil
from datetime import datetime
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QPushButton,
                             QMessageBox, QLabel, QFrame, QLineEdit, QDialog)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QTextDocument
from PyQt6.QtPrintSupport import QPrinter


class MaintenanceModule(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(15)

        title = QLabel("System Maintenance & Annual Processing")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #1a237e;")
        layout.addWidget(title)

        # --- Section 1: Annual Processes (Interest & Final Accounts) ---
        annual_group = QFrame()
        annual_group.setStyleSheet(
            "QFrame { border: 1px solid #ccc; border-radius: 5px; padding: 15px; background-color: white; }")
        annual_layout = QVBoxLayout(annual_group)

        annual_layout.addWidget(QLabel("<b>ANNUAL PROCESSING (वार्षिक प्रक्रियाएं)</b>"))

        self.fy_input = QLineEdit()
        self.fy_input.setPlaceholderText("Enter Financial Year (e.g., 2025-26)")
        annual_layout.addWidget(self.fy_input)

        btn_interest = QPushButton("RUN ANNUAL INTEREST (5% PRODUCT BASIS)")
        btn_interest.setStyleSheet("background-color: #ff9800; color: white; padding: 8px; font-weight: bold;")
        btn_interest.clicked.connect(self.run_annual_interest_process)
        annual_layout.addWidget(btn_interest)

        btn_generate = QPushButton("GENERATE FINAL ACCOUNTS (Trial Balance/P&L/BS)")
        btn_generate.setStyleSheet("background-color: #2e7d32; color: white; padding: 8px; font-weight: bold;")
        btn_generate.clicked.connect(self.generate_final_accounts)
        annual_layout.addWidget(btn_generate)

        layout.addWidget(annual_group)

        # --- Section 2: Database Management ---
        db_group = QFrame()
        db_group.setStyleSheet(
            "QFrame { border: 1px solid #ccc; border-radius: 5px; padding: 15px; background-color: #f9f9f9; }")
        db_layout = QVBoxLayout(db_group)
        db_layout.addWidget(QLabel("<b>DATABASE UTILITIES</b>"))

        btn_layout = QHBoxLayout()
        btn_backup = QPushButton("CREATE BACKUP")
        btn_backup.clicked.connect(self.create_backup)

        btn_integrity = QPushButton("CHECK INTEGRITY")
        btn_integrity.clicked.connect(self.check_integrity)

        btn_layout.addWidget(btn_backup)
        btn_layout.addWidget(btn_integrity)
        db_layout.addLayout(btn_layout)
        layout.addWidget(db_group)

        layout.addStretch()

    def create_backup(self):
        try:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = f"backup_society_{timestamp}.db"
            shutil.copy2("society_data.db", backup_file)
            QMessageBox.information(self, "Backup Success", f"Backup created as:\n{backup_file}")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Backup failed: {e}")

    def check_integrity(self):
        try:
            cursor = self.db.conn.cursor()
            cursor.execute("PRAGMA integrity_check")
            result = cursor.fetchone()[0]
            if result == "ok":
                QMessageBox.information(self, "Integrity", "Database structure is healthy.")
            else:
                QMessageBox.warning(self, "Integrity Alert", f"Issues found: {result}")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def run_annual_interest_process(self):
        now = datetime.now()
        # FY Logic for calculation
        if now.month <= 3:
            fy_start_year, fy_end_year = now.year - 1, now.year
        else:
            fy_start_year, fy_end_year = now.year, now.year + 1

        start_date = f"{fy_start_year}-04-01"
        end_date = f"{fy_end_year}-03-31"
        t_year = fy_end_year

        cursor = self.db.conn.cursor()
        cursor.execute(
            "SELECT is_locked FROM system_locks WHERE process_name = 'subscription_interest' AND last_run_year = ?",
            (t_year,))
        if (res := cursor.fetchone()) and res[0] == 1:
            QMessageBox.warning(self, "Locked", f"Interest for {t_year} already processed.")
            return

        if QMessageBox.question(self, "Confirm",
                                f"Run 5% Interest for FY {fy_start_year}-{fy_end_year}?") == QMessageBox.StandardButton.Yes:
            try:
                cursor.execute("SELECT member_id, name FROM members WHERE status = 'Active'")
                members = cursor.fetchall()
                total = 0
                for mid, name in members:
                    cursor.execute("""
                        WITH RECURSIVE Dates(Date) AS (
                            SELECT ? UNION ALL SELECT DATE(Date, '+1 day') FROM Dates WHERE Date < ?
                        ),
                        DailyBalances AS (
                            SELECT d.Date, (SELECT COALESCE(SUM(CASE WHEN type='CREDIT' THEN amount ELSE -amount END), 0)
                            FROM ledger WHERE member_id = ? AND date <= d.Date AND account_head IN ('Subscription', 'Member Subscription')) AS Balance FROM Dates d
                        )
                        SELECT SUM(Balance) * 0.05 / 365.0 FROM DailyBalances
                    """, (start_date, end_date, mid))
                    interest = cursor.fetchone()[0] or 0
                    if interest > 0:
                        cursor.execute(
                            "INSERT INTO ledger (date, description, type, amount, mode, account_head, member_id) VALUES (?,?,?,?,?,?,?)",
                            (
                            end_date, f"5% Interest (Product Basis) - {name}", "CREDIT", round(interest, 2), "INTERNAL",
                            "Interest on Member Subscription", mid))
                        total += interest

                cursor.execute(
                    "INSERT INTO system_locks (process_name, is_locked, last_run_year) VALUES ('subscription_interest', 1, ?) ON CONFLICT(process_name) DO UPDATE SET is_locked=1, last_run_year=?",
                    (t_year, t_year))
                self.db.conn.commit()
                QMessageBox.information(self, "Success", f"Total Interest Posted: {total:.2f}")
            except Exception as e:
                self.db.conn.rollback()
                QMessageBox.critical(self, "Error", str(e))

    def generate_final_accounts(self):
        fy = self.fy_input.text()
        if not fy:
            QMessageBox.warning(self, "Input Required", "Please enter FY (e.g., 2024-25)")
            return

        try:
            cursor = self.db.conn.cursor()
            # Fetch categorized data
            cursor.execute("""
                SELECT h.category, l.account_head, SUM(CASE WHEN l.type='CREDIT' THEN l.amount ELSE -l.amount END)
                FROM ledger l JOIN account_heads h ON l.account_head = h.head_name_en
                GROUP BY l.account_head
            """)
            data = cursor.fetchall()
            self.create_pdf_report(fy, data)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def create_pdf_report(self, fy, data):
        if not os.path.exists("reports"): os.makedirs("reports")
        pdf_path = os.path.abspath(f"reports/Final_Accounts_{fy.replace('-', '_')}.pdf")

        pl_rows = self._format_rows(data, 'Expense', 'Income')
        bs_rows = self._format_rows(data, 'Liability', 'Asset')

        html = f"""
        <html><body style='font-family: Arial;'>
            <h2 align='center'>HATKESHWAR BACHAT VA SAKH SAHKARI SAMITI LTD.</h2>
            <h3 align='center'>Final Accounts FY {fy}</h3>
            <hr>
            <h4>1. Profit & Loss Account (लाभ-हानि खाता)</h4>
            <table border='1' width='100%' style='border-collapse: collapse; font-size: 12px;'>
                <tr style='background-color: #eee;'><th>Expenses (व्यय)</th><th>Amount</th><th>Incomes (आय)</th><th>Amount</th></tr>
                {pl_rows}
            </table>
            <br>
            <h4>2. Balance Sheet (तुलन पत्र)</h4>
            <table border='1' width='100%' style='border-collapse: collapse; font-size: 12px;'>
                <tr style='background-color: #eee;'><th>Liabilities (दायित्व)</th><th>Amount</th><th>Assets (सम्पत्ति)</th><th>Amount</th></tr>
                {bs_rows}
            </table>
        </body></html>
        """
        doc = QTextDocument();
        doc.setHtml(html)
        printer = QPrinter();
        printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat);
        printer.setOutputFileName(pdf_path)
        doc.print(printer);
        os.startfile(pdf_path)

    def _format_rows(self, data, cat_l, cat_r):
        left = [d for d in data if d[0] == cat_l]
        right = [d for d in data if d[0] == cat_r]
        res = ""
        for i in range(max(len(left), len(right))):
            l = left[i] if i < len(left) else ("", "", 0)
            r = right[i] if i < len(right) else ("", "", 0)
            res += f"<tr><td>{l[1]}</td><td>{abs(l[2]):,.2f}</td><td>{r[1]}</td><td>{abs(r[2]):,.2f}</td></tr>"
        return res