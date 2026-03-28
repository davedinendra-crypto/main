import sqlite3
import pandas as pd
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFormLayout,
                             QLineEdit, QPushButton, QComboBox, QDateEdit,
                             QLabel, QMessageBox, QTableWidget, QTableWidgetItem, QHeaderView)
from PyQt6.QtCore import QDate, Qt


class LedgerModule(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager
        self.init_ui()

    def init_ui(self):
        layout = QVBoxLayout(self)

        # --- SECTION 1: Transaction Entry Form ---
        form_box = QWidget()
        form_layout = QFormLayout(form_box)
        form_layout.addRow(QLabel("<b>Record New Transaction</b>"))

        self.date_in = QDateEdit(calendarPopup=True)
        self.date_in.setDate(QDate.currentDate())

        # Account Heads for Financial Reporting
        self.head_in = QComboBox()
        self.head_in.addItems([
            "Subscription/Shares", "Loan Principal Repayment",
            "Interest Income", "Penal Interest", "Admission Fees",
            "Office Rent", "Printing & Stationery", "Electricity/Bills",
            "Staff Salary", "Bank Charges", "Miscellaneous Expense"
        ])

        # Member Selector (Optional for non-member expenses)
        self.member_selector = QComboBox()
        self.member_selector.addItem("None (General Society Expense)", None)

        self.desc_in = QLineEdit()
        self.type_in = QComboBox()
        self.type_in.addItems(["Receipt", "Payment"])

        self.amount_in = QLineEdit()
        self.mode_in = QComboBox()
        self.mode_in.addItems(["Cash", "Bank"])

        form_layout.addRow("Date:", self.date_in)
        form_layout.addRow("Account Head:", self.head_in)
        form_layout.addRow("Related Member:", self.member_selector)
        form_layout.addRow("Description:", self.desc_in)
        form_layout.addRow("Transaction Type:", self.type_in)
        form_layout.addRow("Amount (Rs.):", self.amount_in)
        form_layout.addRow("Payment Mode:", self.mode_in)

        self.save_btn = QPushButton("Save Transaction")
        self.save_btn.setStyleSheet("background-color: #2e7d32; color: white; height: 30px;")
        self.save_btn.clicked.connect(self.add_transaction)
        form_layout.addRow(self.save_btn)

        layout.addWidget(form_box)

        # --- SECTION 2: Ledger Table ---
        layout.addWidget(QLabel("<b>Transaction History</b>"))
        self.table = QTableWidget()
        self.table.setColumnCount(7)
        self.table.setHorizontalHeaderLabels([
            "Date", "Account Head", "Member", "Description", "Type", "Amount", "Mode"
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)

        self.refresh_ledger_table()
        self.load_members_list()

    def load_members_list(self):
        """Loads active members into the dropdown."""
        try:
            cursor = self.db.conn.cursor()
            cursor.execute("SELECT member_id, name FROM members WHERE status='Active'")
            for m_id, name in cursor.fetchall():
                self.member_selector.addItem(f"HSB{m_id} - {name}", m_id)
        except:
            pass

    def add_transaction(self):
        date = self.date_in.date().toString("yyyy-MM-dd")
        head = self.head_in.currentText()
        member_id = self.member_selector.currentData()
        desc = self.desc_in.text()
        t_type = self.type_in.currentText()
        amount = self.amount_in.text()
        mode = self.mode_in.currentText()

        if not amount:
            QMessageBox.warning(self, "Input Error", "Please enter an amount.")
            return

        try:
            cursor = self.db.conn.cursor()
            cursor.execute("""
                INSERT INTO ledger (date, account_head, member_id, description, type, amount, mode)
                VALUES (?, ?, ?, ?, ?, ?, ?)""",
                           (date, head, member_id, desc, t_type, float(amount), mode))
            self.db.conn.commit()
            QMessageBox.information(self, "Success", "Transaction Recorded!")
            self.refresh_ledger_table()
            self.desc_in.clear()
            self.amount_in.clear()
        except Exception as e:
            QMessageBox.critical(self, "Database Error", str(e))

    def refresh_ledger_table(self):
        self.table.setRowCount(0)
        try:
            cursor = self.db.conn.cursor()
            # Join with members to show the name instead of just the ID
            query = """
                SELECT l.date, l.account_head, m.name, l.description, l.type, l.amount, l.mode 
                FROM ledger l
                LEFT JOIN members m ON l.member_id = m.member_id
                ORDER BY l.date DESC
            """
            cursor.execute(query)
            for r_idx, r_data in enumerate(cursor.fetchall()):
                self.table.insertRow(r_idx)
                for c_idx, val in enumerate(r_data):
                    display_val = str(val) if val is not None else "General"
                    self.table.setItem(r_idx, c_idx, QTableWidgetItem(display_val))
        except:
            pass