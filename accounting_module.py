import os
import time
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit,
                             QPushButton, QMessageBox, QComboBox, QTableWidget,
                             QTableWidgetItem, QHeaderView, QLabel, QFrame, QDateEdit,
                             QCompleter, QInputDialog, QDoubleSpinBox)
from PyQt6.QtCore import QDate, Qt
from PyQt6.QtGui import QColor, QTextDocument
from PyQt6.QtPrintSupport import QPrinter
from vendor_dialog import VendorDialog


class AccountingModule(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager

        self.accounts = ["CASH (रोकड़ पोते)", "BCCB Savings A/C", "BCCB OD A/C", "SBI Savings A/C"]

        if not os.path.exists("receipts"): os.makedirs("receipts")
        if not os.path.exists("reports"): os.makedirs("reports")
        self.init_ui()
        self.load_members_dropdown()
        self.load_heads_from_db()

    def init_ui(self):
        self.setStyleSheet("""
            QWidget { background-color: #f4f7f6; color: black; }
            QFrame { background-color: white; border-radius: 8px; border: 1px solid #dee2e6; }
            QLineEdit, QComboBox, QDateEdit, QDoubleSpinBox { color: black; background-color: white; border: 1px solid #ced4da; padding: 4px; border-radius: 4px; }
            QPushButton { font-weight: bold; padding: 8px; border-radius: 4px; border: none; }
            QLabel#header { color: white; padding: 6px; font-weight: bold; border-top-left-radius: 7px; border-top-right-radius: 7px; }
        """)

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)

        # 1. Top Bar
        top_bar = QHBoxLayout()
        self.balance_lbl = QLabel("Balances: Loading...")
        self.balance_lbl.setStyleSheet(
            "font-size: 14px; color: white; background-color: #1a237e; padding: 8px; border-radius: 5px; font-weight: bold;")
        top_bar.addWidget(self.balance_lbl, 4)

        self.btn_report = QPushButton("GENERATE MONTHLY CLOSING")
        self.btn_report.setStyleSheet("background-color: #ff9800; color: white; height: 35px;")
        self.btn_report.clicked.connect(self.generate_monthly_report)
        top_bar.addWidget(self.btn_report, 1)
        main_layout.addLayout(top_bar)

        # 2. Input Section
        entry_container = QWidget()
        entry_layout = QHBoxLayout(entry_container)
        entry_layout.setContentsMargins(0, 0, 0, 0)

        # --- COL 1: MEMBER COLLECTION ---
        c1 = QFrame();
        v1 = QVBoxLayout(c1);
        lbl1 = QLabel("MEMBER COLLECTION (प्राप्ति)");
        lbl1.setObjectName("header");
        lbl1.setStyleSheet("background-color: #2e7d32;")
        v1.addWidget(lbl1)
        f1 = QFormLayout();
        self.r_date = self._create_date_edit()
        self.r_member = QComboBox();
        self.r_member.setEditable(True)
        self.r_member.currentIndexChanged.connect(self.auto_calculate_dues)

        # Changed to DoubleSpinBox for numeric amounts
        self.amt_sub = QDoubleSpinBox();
        self.amt_sub.setRange(0, 999999999)
        self.amt_emi = QDoubleSpinBox();
        self.amt_emi.setRange(0, 999999999)
        self.amt_shrs = QDoubleSpinBox();
        self.amt_shrs.setRange(0, 999999999)
        self.r_desc = QLineEdit();
        self.r_desc.setPlaceholderText("Description / Narration")
        self.r_mode = QComboBox();
        self.r_mode.addItems(self.accounts)
        f1.addRow("Date:", self.r_date);
        f1.addRow("Member:", self.r_member)
        f1.addRow("Sub.:", self.amt_sub);
        f1.addRow("Loan:", self.amt_emi)
        f1.addRow("Shares:", self.amt_shrs);
        f1.addRow("Desc:", self.r_desc);
        f1.addRow("Mode:", self.r_mode)
        v1.addLayout(f1)
        self.status_lbl = QLabel("Select member...");
        v1.addWidget(self.status_lbl, alignment=Qt.AlignmentFlag.AlignCenter)
        btn_r = QPushButton("SAVE & PRINT RECEIPT");
        btn_r.setStyleSheet("background-color: #2e7d32; color: white; margin: 5px;")
        btn_r.clicked.connect(self.save_bulk_receipt);
        v1.addWidget(btn_r)

        # --- COL 2: CASH / BANK / CONTRA ---
        c2 = QFrame();
        v2 = QVBoxLayout(c2);
        lbl2 = QLabel("CASH / BANK / CONTRA");
        lbl2.setObjectName("header");
        lbl2.setStyleSheet("background-color: #1565c0;")
        v2.addWidget(lbl2)
        f2 = QFormLayout();
        self.g_type = QComboBox();
        self.g_type.addItems(["DEBIT (Payment)", "CREDIT (Income)"])
        self.g_date = self._create_date_edit()
        self.g_member = QComboBox();
        self.g_member.setEditable(True)
        self.g_head = QComboBox();
        self.g_head.setEditable(True)
        self.g_amt = QDoubleSpinBox();
        self.g_amt.setRange(0, 999999999)
        self.g_desc = QLineEdit();
        self.g_desc.setPlaceholderText("Narration")
        self.g_mode = QComboBox();
        self.g_mode.addItems(self.accounts)
        f2.addRow("Type:", self.g_type);
        f2.addRow("Date:", self.g_date)
        f2.addRow("Member:", self.g_member);
        f2.addRow("Head:", self.g_head)
        f2.addRow("Amount:", self.g_amt);
        f2.addRow("Narration:", self.g_desc)
        f2.addRow("Mode:", self.g_mode)
        v2.addLayout(f2)
        btn_g = QPushButton("RECORD TRANSACTION");
        btn_g.setStyleSheet("background-color: #1565c0; color: white; margin: 2px 5px;")
        btn_g.clicked.connect(self.save_general_entry);
        v2.addWidget(btn_g)
        self.btn_contra = QPushButton("CONTRA (CASH <=> BANK)")
        self.btn_contra.setStyleSheet("background-color: #e65100; color: white; margin: 2px 5px;")
        self.btn_contra.clicked.connect(self.record_contra_entry)
        v2.addWidget(self.btn_contra)

        # --- COL 3: ADJUSTMENTS ---
        c3 = QFrame();
        v3 = QVBoxLayout(c3);
        lbl3 = QLabel("Journal Entries (जर्नल प्रविष्टि)");
        lbl3.setObjectName("header");
        lbl3.setStyleSheet("background-color: #455a64;")
        v3.addWidget(lbl3)
        f3 = QFormLayout();
        self.j_date = self._create_date_edit()
        self.j_dr = QComboBox();
        self.j_cr = QComboBox()
        self.j_amt = QDoubleSpinBox();
        self.j_amt.setRange(0, 999999999)
        self.j_desc = QLineEdit();
        self.j_desc.setPlaceholderText("Narration")
        f3.addRow("Date:", self.j_date);
        f3.addRow("Debit (Dr):", self.j_dr)
        f3.addRow("Credit (Cr):", self.j_cr);
        f3.addRow("Amount:", self.j_amt)
        f3.addRow("Narration:", self.j_desc)
        v3.addLayout(f3)
        btn_j = QPushButton("POST JOURNAL ENTRY");
        btn_j.setStyleSheet("background-color: #455a64; color: white; margin: 5px;")
        btn_j.clicked.connect(self.save_journal_entry);
        v3.addWidget(btn_j)
        self.btn_manage_vendors = QPushButton("MANAGE VENDORS")
        self.btn_manage_vendors.setStyleSheet("background-color: #607d8b; color: white; margin: 2px 5px;")
        self.btn_manage_vendors.clicked.connect(self.open_vendor_manager)
        v3.addWidget(self.btn_manage_vendors)

        entry_layout.addWidget(c1);
        entry_layout.addWidget(c2);
        entry_layout.addWidget(c3)
        main_layout.addWidget(entry_container)

        # 3. Transaction Table
        self.table = QTableWidget(0, 7)
        self.table.setHorizontalHeaderLabels(["Date", "Type", "Head", "Member", "Mode", "Amount", "Narration"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.table.setAlternatingRowColors(True)
        main_layout.addWidget(self.table)

        self.refresh_data()

    def _create_date_edit(self):
        de = QDateEdit(calendarPopup=True);
        de.setDate(QDate.currentDate());
        de.setDisplayFormat("dd/MM/yyyy")
        return de

    def _setup_completer(self, combo):
        completer = QCompleter([combo.itemText(i) for i in range(combo.count())])
        completer.setCaseSensitivity(Qt.CaseSensitivity.CaseInsensitive)
        completer.setFilterMode(Qt.MatchFlag.MatchContains)
        combo.setCompleter(completer)

    def refresh_data(self):
        try:
            cursor = self.db.conn.cursor()
            summary = []
            for acc in self.accounts:
                clean_name = acc.split("(")[0].strip()
                cursor.execute("""
                    SELECT 
                        SUM(CASE WHEN type='CREDIT' THEN ABS(amount) ELSE 0 END) - 
                        SUM(CASE WHEN type='DEBIT' THEN ABS(amount) ELSE 0 END)
                    FROM ledger 
                    WHERE mode LIKE ? OR account_head LIKE ?
                """, (f'%{clean_name}%', f'%{clean_name}%'))
                res = cursor.fetchone()
                balance = res[0] if res and res[0] is not None else 0
                if "OD" in acc.upper():
                    status = f"{clean_name}: (OD) ₹{abs(balance):,.2f}"
                else:
                    status = f"{clean_name}: ₹{balance:,.2f}"
                summary.append(status)
            self.balance_lbl.setText("Balances: " + " | ".join(summary))

            cursor.execute(
                "SELECT date, type, account_head, (SELECT name FROM members WHERE member_id=ledger.member_id), mode, amount, description FROM ledger ORDER BY rowid DESC LIMIT 50")
            rows = cursor.fetchall()
            self.table.setRowCount(0)
            for r in rows:
                idx = self.table.rowCount()
                self.table.insertRow(idx)
                for i, v in enumerate(r):
                    val = QDate.fromString(v, "yyyy-MM-dd").toString("dd/MM/yyyy") if i == 0 else str(v)
                    item = QTableWidgetItem(val if v else "-")
                    if i == 1: item.setForeground(QColor("#2e7d32") if v == "CREDIT" else QColor("#d32f2f"))
                    self.table.setItem(idx, i, item)
        except Exception as e:
            print(f"Refresh Error: {e}")

    def load_members_dropdown(self):
        try:
            cursor = self.db.conn.cursor()
            self.r_member.clear()
            self.g_member.clear()
            cursor.execute("SELECT member_id, name FROM members WHERE status = 'Active' ORDER BY member_id")
            members = cursor.fetchall()
            for member in members:
                display_text = f"{member[0]} - {member[1]}"
                # FIX: Store member_id as UserData
                self.r_member.addItem(display_text, userData=member[0])
                self.g_member.addItem(display_text, userData=member[0])
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to load members: {e}")

    def load_heads_from_db(self):
        try:
            cursor = self.db.conn.cursor()
            self.g_head.clear();
            self.j_dr.clear();
            self.j_cr.clear()
            cursor.execute("SELECT head_name_en, head_name_hi, category FROM account_heads")
            for en, hi, cat in cursor.fetchall():
                display_name = f"{en} ({hi})" if hi else en
                if cat in ['Income', 'Expense', 'Asset', 'Liability']:
                    self.g_head.addItem(display_name, en)
                self.j_dr.addItem(display_name, en);
                self.j_cr.addItem(display_name, en)
            self._setup_completer(self.g_head);
            self._setup_completer(self.j_dr);
            self._setup_completer(self.j_cr)
        except Exception as e:
            print(f"Error loading Chart of Accounts: {e}")

    def generate_monthly_report(self):
        try:
            month_year = self.r_date.date().toString("MM-yyyy")
            month_start = self.r_date.date().toString("yyyy-MM-01")
            cursor = self.db.conn.cursor()
            cursor.execute(
                "SELECT date, account_head, type, amount, mode, description FROM ledger WHERE date >= ? ORDER BY date ASC",
                (month_start,))
            records = cursor.fetchall()
            report_path = os.path.abspath(f"reports/Monthly_Closing_{month_year}.pdf")
            html = f"""
            <div style="font-family: Arial; padding: 20px; border: 1px solid #333;">
                <h2 align="center">HATKESHWAR BACHAT VA SAKH SAHKARI SAMITI LTD.</h2>
                <h3 align="center">Monthly Closing Statement - {self.r_date.date().toString('MMMM yyyy')}</h3>
                <hr>
                <table width="100%" border="1" style="border-collapse: collapse; text-align: left;">
                    <tr style="background-color: #f2f2f2;"><th>Date</th><th>Particulars</th><th>Mode</th><th>In (Credit)</th><th>Out (Debit)</th></tr>
            """
            t_in, t_out = 0, 0
            for dt, head, typ, amt, mode, desc in records:
                cin = f"{amt:,.2f}" if typ == "CREDIT" else ""
                cout = f"{amt:,.2f}" if typ == "DEBIT" else ""
                if typ == "CREDIT":
                    t_in += amt
                else:
                    t_out += amt
                html += f"<tr><td>{dt}</td><td>{head} ({desc})</td><td>{mode}</td><td align='right'>{cin}</td><td align='right'>{cout}</td></tr>"
            html += f"""
                    <tr style="background-color: #eee; font-weight: bold;">
                        <td colspan="3" align="right">TOTALS</td><td align="right">₹{t_in:,.2f}</td><td align="right">₹{t_out:,.2f}</td>
                    </tr>
                </table>
                <br><p><b>Net Surplus/Deficit for Month: ₹{t_in - t_out:,.2f}</b></p>
            </div>
            """
            doc = QTextDocument();
            doc.setHtml(html)
            printer = QPrinter(QPrinter.PrinterMode.HighResolution)
            printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
            printer.setOutputFileName(report_path)
            doc.print(printer);
            time.sleep(0.5);
            os.startfile(report_path)
        except Exception as e:
            QMessageBox.critical(self, "Report Error", str(e))

    def save_bulk_receipt(self):
        mid = self.r_member.currentData()
        if not mid: return
        try:
            date_str = self.r_date.date().toString("yyyy-MM-dd")
            mode = self.r_mode.currentText()
            # FIX: Use .value() for DoubleSpinBox
            sub, emi_t, shrs = self.amt_sub.value(), self.amt_emi.value(), self.amt_shrs.value()
            desc = self.r_desc.text().strip()

            cursor = self.db.conn.cursor()
            rid = f"REC-{mid}-{self.r_date.date().toString('yyyyMMdd')}"
            int_p, pri_p = 0, 0

            if emi_t > 0:
                cursor.execute(
                    "SELECT loan_id, balance, interest_rate, last_payment_date, start_date FROM loans WHERE member_id=? AND status='Active'",
                    (mid,))
                loan = cursor.fetchone()
                if loan:
                    days = max(0, QDate.fromString(loan[3] or loan[4], "yyyy-MM-dd").daysTo(self.r_date.date()))
                    int_p = round((loan[1] * (loan[2] / 100) * (days / 365)), 2)
                    pri_p = max(0, emi_t - int_p)
                    cursor.execute(
                        "INSERT INTO ledger (date, type, account_head, member_id, mode, amount, description) VALUES (?, 'CREDIT', 'Loan Interest', ?, ?, ?, ?)",
                        (date_str, mid, mode, int_p, f"{desc} (Int)"))
                    cursor.execute(
                        "INSERT INTO ledger (date, type, account_head, member_id, mode, amount, description) VALUES (?, 'CREDIT', 'Loan Principal', ?, ?, ?, ?)",
                        (date_str, mid, mode, pri_p, f"{desc} (Prin)"))
                    cursor.execute("UPDATE loans SET balance = balance - ?, last_payment_date = ? WHERE loan_id = ?",
                                   (pri_p, date_str, loan[0]))

            if sub > 0: cursor.execute(
                "INSERT INTO ledger (date, type, account_head, member_id, mode, amount, description) VALUES (?, 'CREDIT', 'Subscription', ?, ?, ?, ?)",
                (date_str, mid, mode, sub, desc))
            if shrs > 0: cursor.execute(
                "INSERT INTO ledger (date, type, account_head, member_id, mode, amount, description) VALUES (?, 'CREDIT', 'Shares', ?, ?, ?, ?)",
                (date_str, mid, mode, shrs, desc))

            self.db.conn.commit();
            self.refresh_data()
            self.generate_pdf_receipt(rid, mid, sub, int_p, pri_p, shrs)
            # FIX: Clear SpinBoxes
            self.amt_sub.setValue(0);
            self.amt_emi.setValue(0);
            self.amt_shrs.setValue(0);
            self.r_desc.clear()
            self.r_member.setCurrentIndex(0)
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def open_vendor_manager(self):
        dialog = VendorDialog(self.db, self)
        dialog.exec()
        self.load_heads_from_db()

    def save_general_entry(self):
        try:
            entry_type = "DEBIT" if "DEBIT" in self.g_type.currentText() else "CREDIT"
            date_str = self.g_date.date().toString("yyyy-MM-dd")
            head = self.g_head.currentData() or self.g_head.currentText()
            # FIX: Use .value() for DoubleSpinBox
            amt = self.g_amt.value()
            mode = self.g_mode.currentText()
            mid = self.g_member.currentData()
            desc = self.g_desc.text().strip()

            if not desc: desc = f"{entry_type} for {head}"
            if amt <= 0:
                QMessageBox.warning(self, "Input Error", "Please enter a valid amount.")
                return
            if entry_type == "DEBIT":
                cursor = self.db.conn.cursor()
                clean_mode = mode.split("(")[0].strip()
                cursor.execute("""
                                SELECT SUM(CASE WHEN type='CREDIT' THEN ABS(amount) ELSE -ABS(amount) END) 
                                FROM ledger WHERE mode LIKE ?""", (f'%{clean_mode}%',))
                current_bal = cursor.fetchone()[0] or 0
                if amt > current_bal and "OD" not in mode.upper():
                    QMessageBox.warning(self, "Insufficient Funds",
                                        f"Cannot pay ₹{amt}. Available balance in {clean_mode} is only ₹{current_bal}.")
                    return
            cursor = self.db.conn.cursor()
            cursor.execute("""
                INSERT INTO ledger (date, type, account_head, member_id, mode, amount, description) 
                VALUES (?,?,?,?,?,?,?)""",
                           (date_str, entry_type, head, mid, mode, amt, desc))
            self.db.conn.commit();
            self.refresh_data()
            QMessageBox.information(self, "Success", "Transaction recorded!")
            # FIX: Clear SpinBox
            self.g_amt.setValue(0);
            self.g_desc.clear()
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))

    def record_contra_entry(self):
        try:
            items = ["Cash to Bank", "Bank to Cash"]
            direction, ok = QInputDialog.getItem(self, "Contra Entry", "Direction:", items, 0, False)
            if not ok: return
            bank_accounts = [acc for acc in self.accounts if "CASH" not in acc.upper()]
            bank_choice, ok = QInputDialog.getItem(self, "Select Bank", "Select the Bank Account:", bank_accounts, 0,
                                                   False)
            if not ok: return
            amt, ok = QInputDialog.getDouble(self, "Contra Entry", f"Amount for {direction}:", decimals=2)
            if not ok or amt <= 0: return
            date_str = QDate.currentDate().toString("yyyy-MM-dd")
            if direction == "Cash to Bank":
                narration = f"Deposit: Cash to {bank_choice}"
                cr_head, cr_mode = 'Cash in Hand', 'CASH (रोकड़ पोते)'
                dr_head, dr_mode = bank_choice, bank_choice
            else:
                narration = f"Withdrawal: {bank_choice} to Cash"
                cr_head, cr_mode = bank_choice, bank_choice
                dr_head, dr_mode = 'Cash in Hand', 'CASH (रोकड़ पोते)'
            cursor = self.db.conn.cursor()
            cursor.execute("BEGIN TRANSACTION")
            cursor.execute(
                "INSERT INTO ledger (date, type, account_head, mode, amount, description) VALUES (?, 'CREDIT', ?, ?, ?, ?)",
                (date_str, cr_head, cr_mode, amt, narration))
            cursor.execute(
                "INSERT INTO ledger (date, type, account_head, mode, amount, description) VALUES (?, 'DEBIT', ?, ?, ?, ?)",
                (date_str, dr_head, dr_mode, amt, narration))
            self.db.conn.commit();
            self.refresh_data()
            QMessageBox.information(self, "Success", f"Transfer to {bank_choice} recorded.")
        except Exception as e:
            self.db.conn.rollback();
            QMessageBox.critical(self, "Error", str(e))

    def save_journal_entry(self):
        year = self.j_date.date().year()
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT is_locked FROM system_locks WHERE process_name='final_accounts' AND last_run_year=?",
                       (year,))
        lock_status = cursor.fetchone()
        if lock_status and lock_status[0] == 1:
            QMessageBox.critical(self, "Safety Lock", f"The accounts for {year} are locked.")
            return
        try:
            # FIX: Use .value()
            amt = self.j_amt.value()
            if amt <= 0: return
            dr_head = self.j_dr.currentData() or self.j_dr.currentText()
            cr_head = self.j_cr.currentData() or self.j_cr.currentText()
            date_str = self.j_date.date().toString("yyyy-MM-dd")
            narration = self.j_desc.text().strip()
            cursor = self.db.conn.cursor()
            cursor.execute(
                "INSERT INTO ledger (date, type, account_head, mode, amount, description) VALUES (?, 'DEBIT', ?, 'JOURNAL', ?, ?)",
                (date_str, dr_head, amt, narration))
            cursor.execute(
                "INSERT INTO ledger (date, type, account_head, mode, amount, description) VALUES (?, 'CREDIT', ?, 'JOURNAL', ?, ?)",
                (date_str, cr_head, amt, narration))
            self.db.conn.commit();
            self.refresh_data()
            QMessageBox.information(self, "Success", f"Journal entry posted.")
            # FIX: Clear SpinBox
            self.j_amt.setValue(0);
            self.j_desc.clear()
        except Exception as e:
            self.db.conn.rollback();
            QMessageBox.critical(self, "Error", str(e))

    def auto_calculate_dues(self):
        mid = self.r_member.currentData()
        if not mid: return
        cursor = self.db.conn.cursor()
        cursor.execute(
            "SELECT balance, interest_rate, last_payment_date, start_date FROM loans WHERE member_id=? AND status='Active'",
            (mid,))
        loan = cursor.fetchone()
        if loan:
            bal, rate, l_date, s_date = loan
            days = max(0, QDate.fromString(l_date or s_date, "yyyy-MM-dd").daysTo(self.r_date.date()))
            int_due = round((bal * (rate / 100) * (days / 365)), 2)
            self.status_lbl.setText(f"O/S: ₹{bal:,.2f} | Int Due: ₹{int_due:,.2f}")
            self.amt_emi.setValue(int_due + (bal / 40))

    def generate_pdf_receipt(self, rid, mid, sub, intr, pri, shrs):
        total = sub + intr + pri + shrs
        cursor = self.db.conn.cursor()
        cursor.execute("SELECT name FROM members WHERE member_id=?", (mid,))
        m_name = cursor.fetchone()[0]
        pdf_path = os.path.abspath(f"receipts/{rid}.pdf")
        receipt_html = f"""
        <div style="border: 2px solid #1a237e; padding: 15px; font-family: 'Arial';">
            <h2 align="center">हाटकेश्वर बचत व साख सहकारी समिति लि.</h2>
            <p align="center">Hatkeshwar Bachat Va Sakh Sahkari Samiti Ltd.</p><hr>
            <table width="100%">
                <tr><td><b>No:</b> {rid}</td><td align="right"><b>Date:</b> {self.r_date.date().toString('dd/MM/yyyy')}</td></tr>
                <tr><td><b>Member:</b> {m_name} (HSB-{mid:03d})</td><td align="right"><b>Mode:</b> {self.r_mode.currentText()}</td></tr>
            </table><br>
            <table width="100%" border="1" style="border-collapse: collapse;">
                <tr><th>Description / विवरण</th><th align="right">Amount / राशि</th></tr>
                <tr><td>Subscription (अमानत)</td><td align="right">{sub:,.2f}</td></tr>
                <tr><td>Interest (व्याज)</td><td align="right">{intr:,.2f}</td></tr>
                <tr><td>Principal (किश्त)</td><td align="right">{pri:,.2f}</td></tr>
                <tr><td>Shares (हिस्सा)</td><td align="right">{shrs:,.2f}</td></tr>
                <tr style="background-color: #eee;"><td><b>TOTAL</b></td><td align="right"><b>{total:,.2f}</b></td></tr>
            </table>
        </div>"""
        doc = QTextDocument();
        doc.setHtml(receipt_html + "<br><hr style='border: 1px dashed gray;'><br>" + receipt_html)
        printer = QPrinter(QPrinter.PrinterMode.HighResolution)
        printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
        printer.setOutputFileName(pdf_path)
        doc.print(printer);
        time.sleep(0.3);
        os.startfile(pdf_path)

    def showEvent(self, event):
        super().showEvent(event)
        self.load_members_dropdown()
        self.refresh_data()