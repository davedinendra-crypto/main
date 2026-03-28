import csv
import sqlite3
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit,
                             QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
                             QMessageBox, QCheckBox, QFrame, QLabel, QDateEdit, QFileDialog, QInputDialog, QComboBox)
from PyQt6.QtGui import QColor
from PyQt6.QtCore import Qt, QDate


class MemberModule(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet("""
            QWidget { background-color: #f8f9fa; }
            QLineEdit { background-color: white; border: 1px solid #ccd1d9; border-radius: 4px; padding: 6px; color: #2c3e50; }
            QPushButton { color: white; font-weight: bold; border-radius: 4px; padding: 8px; }
            QTableWidget { background-color: white; border: 1px solid #dee2e6; }
            QHeaderView::section { background-color: #4a90e2; color: white; font-weight: bold; padding: 5px; }
        """)
        self.setStyleSheet("QDateEdit { color: black; background-color: white; }")
        disabled_style = """
                    QLineEdit:read-only {
                        background-color: #e9ecef;
                        color: #495057;
                        border: 1px solid #ced4da;
                    }
                """

        main_layout = QVBoxLayout(self)
        top_container = QHBoxLayout()

        # A. Personal Info Frame
        pers_frame = QFrame()
        pers_frame.setStyleSheet(
            "QFrame { background-color: #e3f2fd; border: 1px solid #bbdefb; border-radius: 8px; } QLabel { color: #0d47a1; font-weight: bold; border: none; }")
        pers_form = QFormLayout(pers_frame)

        self.m_id = QLineEdit();
        self.m_id.setReadOnly(True);
        self.m_id.setPlaceholderText("Auto-generated")
        self.m_name = QLineEdit();
        self.m_gender = QComboBox()
        self.m_gender.addItems(["Male", "Female"])
        self.m_rel = QLineEdit()
        self.m_date = QDateEdit(calendarPopup=True);
        self.m_date.setDisplayFormat("dd-MM-yyyy");
        self.m_date.setDate(QDate.currentDate())
        self.m_mob = QLineEdit();
        self.m_addr = QLineEdit();
        self.m_nom = QLineEdit()
        self.m_share_count = QLineEdit("0.00");
        self.m_share_count.setReadOnly(True)
        self.m_share_bal = QLineEdit("0.00");
        self.m_share_bal.setReadOnly(True)
        self.m_sub_bal = QLineEdit("0.00");
        self.m_sub_bal.setReadOnly(True)
        self.m_share_count.setStyleSheet(disabled_style)
        self.m_share_bal.setStyleSheet(disabled_style)
        self.m_sub_bal.setStyleSheet(disabled_style)


        pers_form.addRow("Member ID:", self.m_id);
        pers_form.addRow("Full Name:", self.m_name)
        pers_form.addRow("Relation:", self.m_rel);
        pers_form.addRow("Joining Date:", self.m_date)
        pers_form.addRow("Gender:", self.m_gender)
        pers_form.addRow("Mobile No:", self.m_mob);
        pers_form.addRow("Address:", self.m_addr)
        pers_form.addRow("Nominee:", self.m_nom);
        pers_form.addRow("No. of Shares:", self.m_share_count)
        pers_form.addRow("Total Share Val:", self.m_share_bal);
        pers_form.addRow("Subscription Bal:", self.m_sub_bal)

        # B. Bank Info & Action Buttons Frame
        bank_frame = QFrame()
        bank_frame.setStyleSheet(
            "QFrame { background-color: #e0f2f1; border: 1px solid #b2dfdb; border-radius: 8px; } QLabel { color: #004d40; font-weight: bold; border: none; }")
        bank_vbox = QVBoxLayout(bank_frame)
        bank_form = QFormLayout()

        self.b_name = QLineEdit();
        self.b_branch = QLineEdit()
        self.b_ifsc = QLineEdit();
        self.b_acc = QLineEdit()

        bank_form.addRow("Bank Name:", self.b_name);
        bank_form.addRow("Branch:", self.b_branch)
        bank_form.addRow("IFSC Code:", self.b_ifsc);
        bank_form.addRow("A/C No:", self.b_acc)
        bank_vbox.addLayout(bank_form)

        bank_vbox.addWidget(QLabel("─── Action Center ───", alignment=Qt.AlignmentFlag.AlignCenter))

        r1 = QHBoxLayout();
        self.btn_add = QPushButton("➕ Add New");
        self.btn_add.setStyleSheet("background-color: #2e7d32;");
        self.btn_upd = QPushButton("🔄 Update");
        self.btn_upd.setStyleSheet("background-color: #1565c0;");
        r1.addWidget(self.btn_add);
        r1.addWidget(self.btn_upd);
        bank_vbox.addLayout(r1)
        r2 = QHBoxLayout();
        self.btn_clr = QPushButton("🧹 Clear");
        self.btn_clr.setStyleSheet("background-color: #616161;");
        self.btn_exp = QPushButton("📤 Export");
        self.btn_exp.setStyleSheet("background-color: #ef6c00;");
        r2.addWidget(self.btn_clr);
        r2.addWidget(self.btn_exp);
        bank_vbox.addLayout(r2)
        r3 = QHBoxLayout();
        self.btn_tmpl = QPushButton("📄 Template");
        self.btn_tmpl.setStyleSheet("background-color: #455a64;");
        self.btn_bulk = QPushButton("📥 Bulk Import");
        self.btn_bulk.setStyleSheet("background-color: #8e44ad;");
        r3.addWidget(self.btn_tmpl);
        r3.addWidget(self.btn_bulk);
        bank_vbox.addLayout(r3)

        self.btn_settle = QPushButton("🔴 Settle & Final Exit")
        self.btn_settle.setStyleSheet("background-color: #d32f2f; height: 35px; margin-top: 5px;")
        bank_vbox.addWidget(self.btn_settle)

        # Signal Connections
        self.btn_add.clicked.connect(self.add_member)
        self.btn_upd.clicked.connect(self.update_member)
        self.btn_clr.clicked.connect(self.clear_fields)
        self.btn_tmpl.clicked.connect(self.download_template)
        self.btn_bulk.clicked.connect(self.bulk_import)
        self.btn_exp.clicked.connect(self.export_data)
        self.btn_settle.clicked.connect(self.handle_ff_settlement)

        top_container.addWidget(pers_frame, 60);
        top_container.addWidget(bank_frame, 40)
        main_layout.addLayout(top_container)

        search_row = QHBoxLayout()
        self.search_input = QLineEdit(placeholderText="🔍 Search by Name or ID...")
        self.search_input.textChanged.connect(self.search_members)
        self.show_closed_cb = QCheckBox("Show Exited Members")
        self.show_closed_cb.stateChanged.connect(self.refresh_table)
        search_row.addWidget(self.search_input, 70);
        search_row.addWidget(self.show_closed_cb, 30)
        main_layout.addLayout(search_row)

        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["Member ID", "Name", "Mobile", "Shares Bal", "Status"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.table.cellClicked.connect(self.load_member)
        main_layout.addWidget(self.table, stretch=1)
        self.refresh_table()

    # --- CORE MEMBER FUNCTIONS ---

    def add_member(self):
        name = self.m_name.text().strip()
        if not name: return QMessageBox.warning(self, "Error", "Name is required!")
        try:
            cursor = self.db.conn.cursor()
            cursor.execute(
                "INSERT INTO members (name, relation_name, gender, mobile, address, nominee, join_date, status) VALUES (?, ?, ?, ?, ?, ?, ?, 'Active')",
                (name, self.m_rel.text(), self.m_mob.text(), self.m_addr.text(), self.m_nom.text(),
                 self.m_date.date().toString("yyyy-MM-dd")))
            mid = cursor.lastrowid
            cursor.execute(
                "INSERT INTO member_bank_details (member_id, bank_name, branch, ifsc_code, account_no) VALUES (?, ?, ?, ?, ?)",
                (mid, self.b_name.text(), self.b_branch.text(), self.b_ifsc.text(), self.b_acc.text()))
            self.db.conn.commit()
            self.refresh_table();
            self.clear_fields()
            msg = QMessageBox(self)
            msg.setWindowTitle("Success")
            msg.setText(f"Member HBS-{mid:03d} Added Successfully!")
            msg.setStyleSheet("QLabel{ color: black; }")

            ok_btn = msg.addButton("OK", QMessageBox.ButtonRole.AcceptRole)
            ok_btn.setStyleSheet("background-color: #2e7d32; color: white; min-width: 80px; font-weight: bold;")

            msg.exec()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def update_member(self):
        mid_display = self.m_id.text()
        if not mid_display: return
        mid = int(mid_display.replace("HBS-", ""))
        try:
            cursor = self.db.conn.cursor()
            cursor.execute(
                "UPDATE members SET name=?, relation_name=?, mobile=?, address=?, nominee=?, join_date=? WHERE member_id=?",
                (self.m_name.text(), self.m_rel.text(), self.m_mob.text(), self.m_addr.text(), self.m_nom.text(),
                 self.m_date.date().toString("yyyy-MM-dd"), mid))
            cursor.execute(
                "INSERT OR REPLACE INTO member_bank_details (member_id, bank_name, branch, ifsc_code, account_no) VALUES (?, ?, ?, ?, ?)",
                (mid, self.b_name.text(), self.b_branch.text(), self.b_ifsc.text(), self.b_acc.text()))
            self.db.conn.commit();
            self.refresh_table()
            msg = QMessageBox(self)
            msg.setWindowTitle("Success")
            msg.setText(f"Member HBS-{mid:03d} Updated Successfully!")
            msg.setStyleSheet("QLabel{ color: black; }")

            ok_btn = msg.addButton("OK", QMessageBox.ButtonRole.AcceptRole)
            ok_btn.setStyleSheet("background-color: #2e7d32; color: white; min-width: 80px; font-weight: bold;")

            msg.exec()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def load_member(self, row, col):
        try:
            raw_id = self.table.item(row, 0).text()
            mid = int(raw_id.replace("HBS-", ""))
            cursor = self.db.conn.cursor()
            cursor.execute("SELECT * FROM members WHERE member_id=?", (mid,))
            m = cursor.fetchone()
            if m:
                self.m_id.setText(f"HBS-{m[0]:03d}")
                self.m_name.setText(str(m[1]));
                self.m_rel.setText(str(m[2]))
                self.m_addr.setText(str(m[4]));
                self.m_mob.setText(str(m[5]))
                self.m_nom.setText(str(m[11]))
                self.m_date.setDate(QDate.fromString(m[7], "yyyy-MM-dd") if m[7] else QDate.currentDate())
                self.m_share_count.setText(f"{m[8]:.2f}");
                self.m_share_bal.setText(f"{m[9]:.2f}");
                self.m_sub_bal.setText(f"{m[10]:.2f}")
            cursor.execute("SELECT bank_name, branch, ifsc_code, account_no FROM member_bank_details WHERE member_id=?",
                           (mid,))
            b = cursor.fetchone()
            if b:
                self.b_name.setText(b[0]);
                self.b_branch.setText(b[1]);
                self.b_ifsc.setText(b[2]);
                self.b_acc.setText(b[3])
            else:
                self.clear_bank_fields()
        except Exception as e:
            print(f"Load Error: {e}")

    def refresh_table(self):
        try:
            cursor = self.db.conn.cursor()
            show_exited = self.show_closed_cb.isChecked()
            query = "SELECT member_id, name, mobile, shares_balance, status FROM members"
            if not show_exited: query += " WHERE status = 'Active'"
            cursor.execute(query)
            rows = cursor.fetchall()
            self.table.setRowCount(0)
            for row in rows:
                idx = self.table.rowCount()
                self.table.insertRow(idx)
                self.table.setItem(idx, 0, QTableWidgetItem(f"HBS-{row[0]:03d}"))
                self.table.setItem(idx, 1, QTableWidgetItem(str(row[1])))
                self.table.setItem(idx, 2, QTableWidgetItem(str(row[2])))
                self.table.setItem(idx, 3, QTableWidgetItem(f"{row[3] or 0:,.2f}"))
                status_item = QTableWidgetItem(row[4])
                status_item.setForeground(QColor("green") if row[4] == 'Active' else QColor("red"))
                self.table.setItem(idx, 4, status_item)
        except Exception as e:
            print(f"Refresh Error: {e}")

    def handle_ff_settlement(self):
        """Processes F&F Settlement with visible font and clear buttons."""
        mid_display = self.m_id.text()
        if self.main_window.current_role != "Admin":
            QMessageBox.critical(self, "Access Denied", "Only Administrators can perform Full & Final Settlements.")
            return
        if not mid_display:
            msg = QMessageBox(self)
            msg.setWindowTitle("Selection Required")
            msg.setIcon(QMessageBox.Icon.Warning)
            msg.setText("Please select a member from the table first.")
            # Explicitly adding a styled OK button
            ok_btn = msg.addButton("OK", QMessageBox.ButtonRole.AcceptRole)
            ok_btn.setStyleSheet("background-color: #2c3e50; color: white; min-width: 60px;")
            # Force black text for the message visibility
            msg.setStyleSheet("QLabel{ color: black; }")
            msg.exec()
            return
        mid = int(mid_display.replace("HBS-", ""))
        today = QDate.currentDate()
        display_date = today.toString("dd/MM/yyyy")
        db_date = today.toString("yyyy-MM-dd")

        try:
            cursor = self.db.conn.cursor()
            cursor.execute("SELECT name, subscription_balance, shares_balance, status FROM members WHERE member_id = ?",
                           (mid,))
            res = cursor.fetchone()
            if not res: return
            name, sub_bal, share_bal, status = res

            if status == 'Exited':
                return QMessageBox.warning(self, "Error", "This member is already marked as 'Exited'.")

            # --- 1. MODE SELECTION DIALOG WITH BLACK FONT ---
            modes = ["CASH", "BCCB Bank", "SBI Bank"]

            # Creating the dialog object to apply specific styling for visibility
            input_dialog = QInputDialog(self)
            input_dialog.setWindowTitle("Select Payment Mode")
            input_dialog.setLabelText(f"Choose payout mode for {name}:")
            input_dialog.setComboBoxItems(modes)
            input_dialog.setOkButtonText("Confirm Mode")
            input_dialog.setCancelButtonText("Go Back")

            # Force black text for the dropdown and label to fix the visibility issue
            input_dialog.setStyleSheet(
                "QWidget { color: black; font-size: 14px; } QPushButton { color: white; background-color: #2c3e50; }")

            if input_dialog.exec() == QInputDialog.DialogCode.Accepted:
                mode = input_dialog.textValue()
            else:
                return

            # --- 2. CALCULATION LOGIC ---
            start_fy = QDate(today.year() if today.month() > 3 else today.year() - 1, 4, 1)
            days_active = start_fy.daysTo(today)
            interest = round((sub_bal * 0.05 * days_active) / 365, 2)

            cursor.execute("SELECT SUM(balance) FROM loans WHERE member_id = ? AND status = 'Active'", (mid,))
            loan_due = cursor.fetchone()[0] or 0
            net_payable = (sub_bal + interest + share_bal) - loan_due

            # --- 3. FINAL CONFIRMATION DIALOG WITH EXPLICIT BUTTONS ---
            summary = (f"Final Settlement for: {name}\n"
                       f"Date: {display_date}\n"
                       f"Mode: {mode}\n"
                       f"----------------------------------\n"
                       f"Sub. Refund:  ₹{sub_bal:,.2f}\n"
                       f"Int. Accrued: ₹{interest:,.2f}\n"
                       f"Share Capital: ₹{share_bal:,.2f}\n"
                       f"LESS Loan:    ₹({loan_due:,.2f})\n"
                       f"----------------------------------\n"
                       f"NET PAYOUT:   ₹{net_payable:,.2f}")

            # --- FINAL CONFIRMATION DIALOG VISIBILITY FIX ---
            msg_box = QMessageBox(self)
            msg_box.setWindowTitle("Confirm Payout")
            msg_box.setIcon(QMessageBox.Icon.Question)
            msg_box.setText(summary)

            # 1. Force black text for the summary and standard button font
            msg_box.setStyleSheet("""
                            QLabel { color: black; font-size: 13px; } 
                            QPushButton { font-weight: bold; min-width: 120px; min-height: 30px; }
                        """)

            msg_box.setStandardButtons(QMessageBox.StandardButton.NoButton)

            # 2. Explicitly set 'color: white' for the text on these colored buttons
            process_btn = msg_box.addButton("✅ Process Payment", QMessageBox.ButtonRole.AcceptRole)
            process_btn.setStyleSheet("background-color: #2e7d32; color: white;")  # Forced white text

            cancel_btn = msg_box.addButton("❌ Cancel", QMessageBox.ButtonRole.RejectRole)
            cancel_btn.setStyleSheet("background-color: #c62828; color: white;")  # Forced white text

            msg_box.exec()

            # CHECK which button was clicked
            if msg_box.clickedButton() == process_btn:
                # ... [Your Database Update Code] ...
                cursor.execute(
                    "UPDATE members SET status='Exited', subscription_balance=0, shares_balance=0 WHERE member_id=?",
                    (mid,))
                cursor.execute("UPDATE loans SET status='Settled', balance=0 WHERE member_id=?", (mid,))

                cursor.execute("""
                                INSERT INTO ledger (date, description, type, amount, mode, account_head, member_id) 
                                VALUES (?, ?, 'DEBIT', ?, ?, 'F&F Settlement', ?)
                            """, (db_date, f"F&F Payout to {name}", abs(net_payable), mode, mid))

                self.db.conn.commit()

                # Signal for the accounting/loan tabs to refresh
                if hasattr(self, 'main_window') and self.main_window:
                    self.main_window.on_transaction_saved()
                else:
                    self.refresh_table()

                self.clear_fields()
                QMessageBox.information(self, "Success", "Settlement complete and Ledger updated.")
                self.main_window.log_action("F&F Settlement", f"Settled HBS-{mid} for {name}. Payout: {net_payable}")

        except Exception as e:
            self.db.conn.rollback()
            QMessageBox.critical(self, "Error", f"Settlement failed: {str(e)}")

    def search_members(self):
        text = self.search_input.text().strip().upper()
        clean_id = text.replace("HBS-", "").lstrip('0')
        try:
            cursor = self.db.conn.cursor()
            cursor.execute(
                "SELECT member_id, name, mobile, shares_balance, status FROM members WHERE (name LIKE ? OR member_id LIKE ?)",
                (f'%{text}%', f'%{clean_id}%'))
            rows = cursor.fetchall()
            self.table.setRowCount(0)
            for row in rows:
                idx = self.table.rowCount()
                self.table.insertRow(idx)
                self.table.setItem(idx, 0, QTableWidgetItem(f"HBS-{row[0]:03d}"))
                self.table.setItem(idx, 1, QTableWidgetItem(str(row[1])))
                self.table.setItem(idx, 2, QTableWidgetItem(str(row[2])))
                self.table.setItem(idx, 3, QTableWidgetItem(f"{row[3] or 0:,.2f}"))
                self.table.setItem(idx, 4, QTableWidgetItem(row[4]))
        except Exception as e:
            print(f"Search Error: {e}")

    def clear_fields(self):
        for f in [self.m_id, self.m_name, self.m_rel, self.m_mob, self.m_addr, self.m_nom]: f.clear()
        self.m_date.setDate(QDate.currentDate())
        self.m_share_count.setText("0.00");
        self.m_share_bal.setText("0.00");
        self.m_sub_bal.setText("0.00")
        self.clear_bank_fields();
        self.table.clearSelection()

    def clear_bank_fields(self):
        for f in [self.b_name, self.b_branch, self.b_ifsc, self.b_acc]: f.clear()

    def download_template(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save Template", "member_template.csv", "CSV Files (*.csv)")
        if path:
            with open(path, 'w', newline='') as f:
                csv.writer(f).writerow(
                    ["member_id", "name", "relation_name", "gender", "address", "mobile", "join_date", "shares",
                     "shares_balance", "subscription_balance", "nominee", "status", "bank_name", "branch", "ifsc_code",
                     "account_no"])

    def bulk_import(self):
        path, _ = QFileDialog.getOpenFileName(self, "Import CSV", "", "CSV Files (*.csv)")
        if not path: return
        try:
            with open(path, 'r') as f:
                reader = csv.DictReader(f)
                cursor = self.db.conn.cursor()
                for row in reader:
                    cursor.execute(
                        "INSERT INTO members (member_id, name, relation_name, address, mobile, join_date, shares, shares_balance, subscription_balance, nominee, status) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (row['member_id'], row['name'], row['relation_name'], row['address'], row['mobile'],
                         row['join_date'], row['shares'], row['shares_balance'], row['subscription_balance'],
                         row['nominee'], row['status']))
                    cursor.execute(
                        "INSERT INTO member_bank_details (member_id, bank_name, branch, ifsc_code, account_no) VALUES (?, ?, ?, ?, ?)",
                        (row['member_id'], row['bank_name'], row['branch'], row['ifsc_code'], row['account_no']))
                self.db.conn.commit();
                self.refresh_table()
                QMessageBox.information(self, "Success", "Bulk Import Done")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def export_data(self):
        path, _ = QFileDialog.getSaveFileName(self, "Export Members", "members.csv", "CSV Files (*.csv)")
        if path:
            cursor = self.db.conn.cursor()
            cursor.execute("SELECT * FROM members")
            rows = cursor.fetchall()
            with open(path, 'w', newline='') as f:
                writer = csv.writer(f)
                writer.writerow(
                    ["ID", "Name", "Relation", "Gender", "Address", "Mobile", "Phone", "Join Date", "Shares",
                     "Share Bal", "Sub Bal", "Nominee", "Status"])
                writer.writerows(rows)
            QMessageBox.information(self, "Success", "Exported")