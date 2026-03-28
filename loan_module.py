from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit,
                             QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
                             QMessageBox, QFrame, QLabel, QDateEdit, QGroupBox)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QColor
import math


class LoanModule(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager
        self.init_ui()

    def init_ui(self):
        # GLOBAL UI FIX: Forces dark text and white background for ALL calendar popups
        self.setStyleSheet("""
            QCalendarWidget QWidget { color: black; }
            QCalendarWidget QAbstractItemView { color: black; background-color: white; }
            QDateEdit { color: black; background-color: white; }
            QGroupBox { font-weight: bold; border: 1px solid #dcdde1; margin-top: 10px; }
            QGroupBox::title { subcontrol-origin: margin; left: 10px; padding: 0 3px; }
        """)

        main_layout = QVBoxLayout(self)

        # --- SECTION 1: NEW DISBURSEMENT ---
        disburse_group = QGroupBox("New Loan Disbursement")
        disburse_layout = QHBoxLayout(disburse_group)

        # Left: Member Info
        m_form = QFormLayout()
        self.m_id_input = QLineEdit()
        self.m_id_input.setPlaceholderText("e.g., HBS-007")
        self.m_name_disp = QLineEdit();
        self.m_name_disp.setReadOnly(True)
        self.m_id_input.textChanged.connect(self.lookup_member)
        m_form.addRow("Member ID:", self.m_id_input)
        m_form.addRow("Name:", self.m_name_disp)

        # Right: Loan Details
        l_form = QFormLayout()
        self.loan_amt = QLineEdit()
        self.int_rate = QLineEdit("9.25")
        self.penal_rate = QLineEdit("3.0")
        self.loan_date = QDateEdit(calendarPopup=True)
        self.loan_date.setDisplayFormat("dd-MM-yyyy")
        self.loan_date.setDate(QDate.currentDate())
        self.loan_date.setStyleSheet("background-color: white; color: black; padding: 4px;")
        l_form.addRow("Amount (₹):", self.loan_amt)
        l_form.addRow("Interest (%):", self.int_rate)
        l_form.addRow("Penal (%):", self.penal_rate)
        l_form.addRow("Date:", self.loan_date)

        self.btn_disburse = QPushButton("💰 Disburse New Loan")
        self.btn_disburse.setStyleSheet("background-color: #27ae60; color: white; padding: 15px;")
        self.btn_disburse.clicked.connect(self.issue_loan)

        disburse_layout.addLayout(m_form)
        disburse_layout.addLayout(l_form)
        disburse_layout.addWidget(self.btn_disburse)
        main_layout.addWidget(disburse_group)

        # --- SECTION 2: DUE CALCULATION & SETTLEMENT ---
        settle_group = QGroupBox("Calculate Dues & Full Settlement")
        settle_layout = QHBoxLayout(settle_group)

        self.calc_mid = QLineEdit();
        self.calc_mid.setPlaceholderText("HBS-ID")
        self.due_display = QLabel("Principal: 0 | Interest: 0 | Penal: 0 | Total: 0")
        self.due_display.setStyleSheet("color: #c0392b; font-size: 13px;")

        btn_calc = QPushButton("📊 Calculate Dues")
        btn_calc.clicked.connect(self.calculate_current_dues)

        self.btn_settle = QPushButton("🏁 Full Settlement")
        self.btn_settle.setStyleSheet("background-color: #2980b9; color: white;")
        self.btn_settle.clicked.connect(self.perform_settlement)

        settle_layout.addWidget(QLabel("Member ID:"))
        settle_layout.addWidget(self.calc_mid)
        settle_layout.addWidget(btn_calc)
        settle_layout.addWidget(self.due_display)
        settle_layout.addWidget(self.btn_settle)
        main_layout.addWidget(settle_group)

        # --- SECTION 3: ACTIVE LOANS TABLE ---
        self.loan_table = QTableWidget(0, 7)
        self.loan_table.setHorizontalHeaderLabels(
            ["ID", "Member", "Principal", "Balance", "Rate", "Start Date", "Status"])
        self.loan_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        main_layout.addWidget(self.loan_table)

        self.refresh_loan_table()

    def lookup_member(self):
        mid_raw = self.m_id_input.text().upper().replace("HBS-", "").lstrip('0')
        if not mid_raw: return
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT name FROM members WHERE member_id=?", (mid_raw,))
        res = cursor.fetchone()
        self.m_name_disp.setText(res[0] if res else "Not Found")

    def calculate_current_dues(self):
        mid_raw = self.calc_mid.text().upper().replace("HBS-", "").lstrip('0')
        if not mid_raw: return

        cursor = self.db.conn.cursor()
        cursor.execute("""SELECT principal, balance, interest_rate, penal_rate, start_date 
                          FROM loans WHERE member_id=? AND status='Active'""", (mid_raw,))
        loan = cursor.fetchone()

        if not loan:
            self.due_display.setText("No active loan found for this member.")
            return

        principal, balance, i_rate, p_rate, start_date_str = loan
        start_date = QDate.fromString(start_date_str, "yyyy-MM-dd")
        days = start_date.daysTo(QDate.currentDate())

        # Simple interest calculation for society purposes
        interest = (balance * (i_rate / 100) * (days / 365))
        penal = 0
        if days > 30:  # Example: Penal starts after 30 days
            penal = (balance * (p_rate / 100) * (days / 365))

        total = balance + interest + penal
        self.due_display.setText(
            f"Bal: {balance:,.2f} | Int: {interest:,.2f} | Penal: {penal:,.2f} | Total: ₹{total:,.2f}")
        return balance, interest, penal

    def perform_settlement(self):
        mid_raw = self.calc_mid.text().upper().replace("HBS-", "").lstrip('0')
        dues = self.calculate_current_dues()
        if not dues: return

        bal, i_val, p_val = dues
        reply = QMessageBox.question(self, "Confirm Settlement",
                                     f"Receive total ₹{bal + i_val + p_val:,.2f} and close loan?",
                                     QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        if reply == QMessageBox.StandardButton.Yes:
            cursor = self.db.conn.cursor()
            date_now = QDate.currentDate().toString("yyyy-MM-dd")
            # 1. Update Loan Status
            cursor.execute("UPDATE loans SET balance=0, status='Closed' WHERE member_id=? AND status='Active'",
                           (mid_raw,))
            # 2. Ledger Entries for Recovery
            cursor.execute(
                "INSERT INTO ledger (date, description, type, amount, mode, account_head, member_id) VALUES (?,?,?,?,?,?,?)",
                (date_now, "Full Loan Settlement", "CREDIT", bal, "CASH", "LOAN RECOVERY", mid_raw))
            cursor.execute(
                "INSERT INTO ledger (date, description, type, amount, mode, account_head, member_id) VALUES (?,?,?,?,?,?,?)",
                (date_now, "Interest & Penal Collected", "CREDIT", i_val + p_val, "CASH", "INTEREST INCOME", mid_raw))

            self.db.conn.commit()
            self.refresh_loan_table()
            QMessageBox.information(self, "Success", "Loan closed and ledger updated.")

    def issue_loan(self):  # Keeping function name same to avoid breaking UI connections
        try:
            mid_raw = self.m_id_input.text().upper().replace("HBS-", "").replace("HSB", "").strip()
            if not mid_raw: return
            mid = int(mid_raw)
            amt = float(self.loan_amt.text() or 0)
            rate = float(self.int_rate.text() or 0)
            penal = float(self.penal_rate.text() or 0)
            date_str = self.loan_date.date().toString("yyyy-MM-dd")

            cursor = self.db.conn.cursor()

            # --- STEP 1: PREVENT DOUBLE SANCTION ---
            # Check for existing Active or already Sanctioned loan
            cursor.execute("SELECT loan_id, status FROM loans WHERE member_id=? AND status IN ('Active', 'Sanctioned')",
                           (mid,))
            existing = cursor.fetchone()

            if existing:
                QMessageBox.warning(self, "Pending Loan",
                                    f"Member HSB-{mid:03d} already has a loan with status: {existing[1]}.\n"
                                    "You cannot sanction a new loan until the previous one is closed.")
                return

            # --- STEP 2: SAVE AS SANCTIONED ---
            # No ledger entry here. This is just the approval.
            cursor.execute("""INSERT INTO loans (member_id, principal, balance, interest_rate, penal_rate, start_date, status)
                              VALUES (?, ?, ?, ?, ?, ?, 'Sanctioned')""",
                           (mid, amt, amt, rate, penal, date_str))

            self.db.conn.commit()
            self.refresh_loan_table()

            QMessageBox.information(self, "Loan Sanctioned",
                                    f"Loan for HSB-{mid:03d} has been sanctioned for ₹{amt:,.2f}.\n\n"
                                    "IMPORTANT: Now go to the ACCOUNTING TAB to disburse the cash/bank payment.")

            # Clear fields
            self.loan_amt.clear()
            self.m_id_input.clear()
            self.m_name_disp.clear()

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not sanction: {str(e)}")

    def refresh_loan_table(self):
        cursor = self.db.conn.cursor()
        cursor.execute("""SELECT l.loan_id, m.name, l.principal, l.balance, l.interest_rate, l.start_date, l.status 
                          FROM loans l JOIN members m ON l.member_id = m.member_id ORDER BY l.loan_id DESC""")
        rows = cursor.fetchall()
        self.loan_table.setRowCount(0)
        for row in rows:
            idx = self.loan_table.rowCount()
            self.loan_table.insertRow(idx)
            for i, val in enumerate(row):
                item = QTableWidgetItem(str(val))
                if i == 6 and val == 'Active': item.setForeground(QColor("green"))
                self.loan_table.setItem(idx, i, item)