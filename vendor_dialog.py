from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
                             QLineEdit, QPushButton, QTableWidget,
                             QTableWidgetItem, QMessageBox, QHeaderView, QLabel)
from PyQt6.QtCore import Qt


class VendorDialog(QDialog):
    def __init__(self, db_manager, parent=None):
        super().__init__(parent)
        self.db = db_manager
        self.setWindowTitle("Vendor Management")
        self.resize(600, 500)
        self.init_ui()
        self.load_vendors()

    def init_ui(self):
        main_layout = QVBoxLayout(self)

        # --- Input Section ---
        input_frame = QFormLayout()
        self.name_en = QLineEdit()
        self.name_hi = QLineEdit()
        input_frame.addRow("Vendor Name (EN):", self.name_en)
        input_frame.addRow("Vendor Name (HI):", self.name_hi)

        btn_add = QPushButton("Add Vendor")
        btn_add.setStyleSheet("background-color: #2e7d32; color: white; font-weight: bold; padding: 5px;")
        btn_add.clicked.connect(self.add_vendor)

        main_layout.addLayout(input_frame)
        main_layout.addWidget(btn_add)
        main_layout.addWidget(QLabel("Current Vendors & Balances (Liabilities):"))

        # --- Table Section ---
        self.table = QTableWidget(0, 3)
        self.table.setHorizontalHeaderLabels(["Vendor Name", "Balance (₹)", "Status"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        main_layout.addWidget(self.table)

    def load_vendors(self):
        """Fetches all vendors (Liabilities) and calculates their balance."""
        self.table.setRowCount(0)
        cursor = self.db.conn.cursor()

        # Fetch vendors from account_heads
        cursor.execute("SELECT head_name_en FROM account_heads WHERE category='Liability'")
        vendors = cursor.fetchall()

        for vendor in vendors:
            vendor_name = vendor[0]

            # Calculate Balance: Vendor Liability Increases on CREDIT, Decreases on DEBIT
            cursor.execute("""
                SELECT SUM(CASE WHEN type='CREDIT' THEN amount ELSE -amount END)
                FROM ledger WHERE account_head = ?
            """, (vendor_name,))
            res = cursor.fetchone()
            balance = res[0] if res and res[0] is not None else 0

            row = self.table.rowCount()
            self.table.insertRow(row)
            self.table.setItem(row, 0, QTableWidgetItem(vendor_name))
            self.table.setItem(row, 1, QTableWidgetItem(f"{balance:,.2f}"))

            status = "Owed to Vendor" if balance > 0 else "Balanced/Advance"
            item_status = QTableWidgetItem(status)
            if balance > 0: item_status.setForeground(Qt.GlobalColor.red)
            self.table.setItem(row, 2, item_status)

    def add_vendor(self):
        name_en = self.name_en.text().strip()
        name_hi = self.name_hi.text().strip()

        if not name_en:
            QMessageBox.warning(self, "Input Error", "Vendor Name (EN) is required.")
            return

        try:
            cursor = self.db.conn.cursor()
            # Add to account_heads table as a Liability
            cursor.execute("""
                INSERT INTO account_heads (head_name_en, head_name_hi, category) 
                VALUES (?, ?, 'Liability')
            """, (name_en, name_hi))
            self.db.conn.commit()
            QMessageBox.information(self, "Success", f"Vendor {name_en} added.")
            self.name_en.clear()
            self.name_hi.clear()
            self.load_vendors()
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Could not add vendor: {e}")