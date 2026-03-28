import os
from datetime import datetime
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QPushButton, QLabel, QTextBrowser,
                             QMessageBox, QFileDialog, QInputDialog, QGridLayout, QDialog, QDateEdit, QHBoxLayout,
                             QFrame)
from PyQt6.QtGui import QTextDocument, QPageLayout, QPageSize
from PyQt6.QtPrintSupport import QPrinter
from PyQt6.QtCore import Qt, QDate, QMarginsF, QSizeF
import re
from utils import Alert


class ReportPreviewDialog(QDialog):
    def __init__(self, html_content, title, parent=None):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.resize(1100, 850)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)

        self.browser = QTextBrowser()
        self.browser.setStyleSheet("background-color: white; border: 2px solid #2c3e50;")
        self.browser.setHtml(html_content)
        layout.addWidget(self.browser)

        # Button Container with high contrast
        btn_frame = QFrame()
        btn_frame.setStyleSheet("background-color: #f1f1f1; border-top: 2px solid #2c3e50;")
        btn_layout = QHBoxLayout(btn_frame)
        btn_layout.setContentsMargins(10, 10, 10, 10)

        self.save_btn = QPushButton("💾 SAVE AS PDF (सुरक्षित करें)")
        self.save_btn.setStyleSheet("""
            QPushButton { 
                background-color: #27ae60; color: white; padding: 15px; 
                font-weight: bold; font-size: 14px; min-width: 250px; border: 2px solid #1e8449;
            }
            QPushButton:hover { background-color: #2ecc71; }
        """)
        self.save_btn.clicked.connect(self.accept)

        self.close_btn = QPushButton("✖ CLOSE (बंद करें)")
        self.close_btn.setStyleSheet("""
            QPushButton { 
                background-color: #c0392b; color: white; padding: 15px; 
                font-weight: bold; font-size: 14px; min-width: 150px; border: 2px solid #943126;
            }
            QPushButton:hover { background-color: #e74c3c; }
        """)
        self.close_btn.clicked.connect(self.reject)

        btn_layout.addStretch()
        btn_layout.addWidget(self.save_btn)
        btn_layout.addWidget(self.close_btn)
        layout.addWidget(btn_frame)


class DateRangeDialog(QDialog):
    def __init__(self, parent=None, title="Select Period"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(350)
        layout = QVBoxLayout(self)
        curr = QDate.currentDate()
        f_year = curr.year() if curr.month() >= 4 else curr.year() - 1
        self.start_date = QDateEdit(QDate(f_year, 4, 1))
        self.start_date.setCalendarPopup(True)
        self.end_date = QDateEdit(curr)
        self.end_date.setCalendarPopup(True)
        layout.addWidget(QLabel("<b>Select Date Range (समयावधि चुनें):</b>"))
        layout.addWidget(self.start_date)
        layout.addWidget(self.end_date)
        gen_btn = QPushButton("View Report (रिपोर्ट देखें)")
        gen_btn.setStyleSheet("background-color: #2c3e50; color: white; padding: 10px; font-weight: bold;")
        gen_btn.clicked.connect(self.accept)
        layout.addWidget(gen_btn)

class ReportModule(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager
        self.society_name = "हाटकेश्वर बचत व साख सहकारी समिति लि. बांसवाड़ा"
        self.init_ui()

    def init_ui(self):
        # ... [UI Initialization remains the same] ...
        main_layout = QVBoxLayout(self)
        header_frame = QFrame()
        header_frame.setStyleSheet(
            "background-color: #f8f9fa; border-bottom: 3px solid #2c3e50; border-radius: 10px;")
        header_layout = QVBoxLayout(header_frame)
        title_label = QLabel(self.society_name)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title_label.setStyleSheet("font-size: 28px; font-weight: bold; color: #2c3e50; padding-top: 10px;")
        sub_title = QLabel("रिपोर्टिंग मॉड्यूल (Financial Reporting Center)")
        sub_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sub_title.setStyleSheet("font-size: 16px; color: #7f8c8d; padding-bottom: 10px;")
        header_layout.addWidget(title_label)
        header_layout.addWidget(sub_title)
        main_layout.addWidget(header_frame)

        self.setStyleSheet("""
            QPushButton { background-color: #34495e; color: white; padding: 15px; border-radius: 8px; font-weight: bold; font-size: 13px; min-width: 220px; text-align: left; border-left: 5px solid #1abc9c; }
            QPushButton:hover { background-color: #2c3e50; border-left: 5px solid #f1c40f; }
        """)

        grid = QGridLayout()
        grid.setSpacing(15)
        self.add_btn(grid, "📖 रोकड बही (Cash Book)", self.generate_cash_book, 0, 0)
        self.add_btn(grid, "⚖️ ट्रायल बैलेंस (Trial Balance)", self.generate_trial_balance, 0, 1)
        self.add_btn(grid, "🧾 प्राप्ति-भुगतान (R & P Account)", self.generate_receipts_payments, 1, 0)
        self.add_btn(grid, "📉 लाभ-हानि खाता (P&L Account)", self.generate_profit_loss, 1, 1)
        self.add_btn(grid, "🏛️ तुलन पत्र (Balance Sheet)", self.generate_balance_sheet, 2, 0)
        self.add_btn(grid, "📊 मासिक प्रगति (Monthly Progress)", self.generate_monthly_report, 2, 1)
        self.add_btn(grid, "💳 पासबुक प्रिंट (Pass Book)", self.generate_passbook, 3, 0)
        self.add_btn(grid, "🏠 अचल संपत्ति (Fixed Assets)", self.generate_fixed_assets, 3, 1)
        self.add_btn(grid, "💎 हिस्सा रजिस्टर (Share Register)", self.generate_share_register, 4, 0)
        self.add_btn(grid, "📅 सदस्य अमानत (Subscription)", self.generate_subscription_ledger, 4, 1)
        self.add_btn(grid, "📝 ऋण खाता (Loan Statement)", self.generate_loan_statement, 5, 0)

        main_layout.addLayout(grid)
        main_layout.addStretch()

    def add_btn(self, layout, text, callback, row, col):
        btn = QPushButton(text)
        btn.clicked.connect(callback)
        layout.addWidget(btn, row, col)

    def _get_styles(self):
        return """
        <style>
            body { font-family: 'Segoe UI', Arial; margin: 10px; }
            .header { text-align: center; margin-bottom: 20px; border-bottom: 2px solid #2c3e50; padding-bottom: 10px; }
            table { width: 100%; border-collapse: collapse; margin-top: 10px; table-layout: fixed; }
            th { background-color: #f2f2f2; border: 1px solid #000; padding: 8px; font-size: 12px; }
            td { border: 1px solid #000; padding: 6px; font-size: 11px; word-wrap: break-word; }
            .amt { text-align: right; font-family: 'Courier New'; font-weight: bold; }
            .total-row { background-color: #eee; font-weight: bold; }
        </style>
        """

    def _preview_and_save(self, html, title, filename):
        dlg = ReportPreviewDialog(html, title, self)
        if dlg.exec():
            path, _ = QFileDialog.getSaveFileName(self, "Save PDF", f"{filename}.pdf", "PDF Files (*.pdf)")
            if path:
                printer = QPrinter(QPrinter.PrinterMode.HighResolution)
                printer.setOutputFormat(QPrinter.OutputFormat.PdfFormat)
                printer.setOutputFileName(path)

                # Standard A4 Setup
                layout = QPageLayout(QPageSize(QPageSize.PageSizeId.A4),
                                     QPageLayout.Orientation.Portrait, QMarginsF(15, 15, 15, 15))
                printer.setPageLayout(layout)

                doc = QTextDocument()
                # NEW FIX: Set the width based on standard A4 points (approx 800)
                # instead of fetching from the printer resolution, which caused the crash.
                doc.setPageSize(QSizeF(printer.pageRect(QPrinter.Unit.Point).size()))

                doc.setHtml(html)
                doc.print(printer)
                Alert.info(self, "Success", "Report saved successfully.")

    def _get_member_info(self):
        """Robust member lookup to ensure reports aren't blank"""
        val, ok = QInputDialog.getText(self, "Member Search", "Enter HSB-ID or Member Name:")
        if not ok or not val: return None

        # Clean ID (e.g., 'HSB-010' -> '10')
        clean_id = val.upper().replace("HSB-", "").strip()

        cursor = self.db.conn.cursor()
        cursor.execute("""
            SELECT member_id, name, head_id FROM members 
            WHERE member_id = ? OR name LIKE ?
        """, (clean_id, f"%{val}%"))
        return cursor.fetchone()


    def _get_bilingual_header(self, title, sd, ed, m_name=None, m_id=None):
        name_info = f"<div style='text-align:left;'><b>Member:</b> {m_name} | <b>ID:</b> {m_id}</div>" if m_name else ""
        return f"""
        <div class='header'>
            <h2 style='margin:0;'>{self.society_name}</h2>
            <h4 style='margin:5px;'>बांसवाड़ा (राजस्थान)</h4>
            <h3 style='margin:10px; text-decoration: underline; color: #2c3e50;'>{title}</h3>
            <div style='display: flex; justify-content: space-between;'>
                <span><b>Period:</b> {sd} to {ed}</span>
                {name_info}
            </div>
        </div>
        """


    # --- REPORTS IMPLEMENTATION ---

    def generate_receipts_payments(self):
        dlg = DateRangeDialog(self, "Receipts & Payments")
        if not dlg.exec(): return
        sd, ed = dlg.start_date.date().toString("yyyy-MM-dd"), dlg.end_date.date().toString("yyyy-MM-dd")
        cursor = self.db.conn.cursor()
        cursor.execute("""
            SELECT COALESCE(h.head_name_hi, h.head_name_en), 
            SUM(CASE WHEN l.type='CREDIT' THEN l.amount ELSE 0 END) as rec,
            SUM(CASE WHEN l.type='DEBIT' THEN l.amount ELSE 0 END) as pay
            FROM account_heads h JOIN ledger l ON h.head_id = l.account_head
            WHERE l.date BETWEEN ? AND ? GROUP BY h.head_id
        """, (sd, ed))
        data = cursor.fetchall()
        l_items = [[r[0], r[1]] for r in data if r[1] > 0]
        r_items = [[r[0], r[2]] for r in data if r[2] > 0]
        comb = ""
        t_l, t_r = sum(i[1] for i in l_items), sum(i[1] for i in r_items)
        for i in range(max(len(l_items), len(r_items))):
            ln, la = l_items[i] if i < len(l_items) else ("", 0)
            rn, ra = r_items[i] if i < len(r_items) else ("", 0)
            la_s, ra_s = (f"{x:,.2f}" if x > 0 else "" for x in [la, ra])
            comb += f"<tr><td>{ln}</td><td class='amt'>{la_s}</td><td>{rn}</td><td class='amt'>{ra_s}</td></tr>"

        html = self._get_styles() + self._get_bilingual_header("प्राप्ति-भुगतान (RECEIPTS & PAYMENTS)", sd, ed) + \
               f"<table><tr><th>Receipts</th><th>Amt</th><th>Payments</th><th>Amt</th></tr>{comb}<tr class='total-row'><td>TOTAL</td><td class='amt'>{t_l:,.2f}</td><td>TOTAL</td><td class='amt'>{t_r:,.2f}</td></tr></table>"
        self._preview_and_save(html, "R&P Report", "ReceiptsPayments")

    def generate_cash_book(self):
        """Fixed 'b_rec' error, reversed Receipt/Payment logic, and added sorting"""
        dlg = DateRangeDialog(self, "Cash & Bank Book")
        if not dlg.exec(): return

        sd, ed = dlg.start_date.date(), dlg.end_date.date()
        cursor = self.db.conn.cursor()

        # 1. Fetch data and handle mixed date formats manually
        cursor.execute("""
            SELECT l.date, h.head_name_hi, l.description, l.amount, l.type, l.mode 
            FROM ledger l 
            JOIN account_heads h ON l.account_head = h.head_id 
        """)

        raw_data = cursor.fetchall()
        processed_data = []

        for row in raw_data:
            dt_str, head, desc, amt, t_type, mode = row
            try:
                p = dt_str.replace('/', '-').split('-')
                # Check if YYYY-MM-DD or DD-MM-YYYY
                d_obj = QDate(int(p[0]), int(p[1]), int(p[2])) if len(p[0]) == 4 else QDate(int(p[2]), int(p[1]),
                                                                                            int(p[0]))
                processed_data.append((d_obj, head, desc, amt, t_type, mode))
            except:
                continue

        # 2. Sort chronologically so 2025 comes before 2026
        processed_data.sort(key=lambda x: x[0])

        rows_html = ""
        op_cash, op_bank = 0.0, 0.0
        cur_cash, cur_bank = 0.0, 0.0

        for d_obj, head, desc, amt, t_type, mode in processed_data:
            m_lower = str(mode).lower()

            # --- UPDATED ACCOUNTING LOGIC ---
            # For the society:
            # Ledger CREDIT = Money In (Receipt)
            # Ledger DEBIT = Money Out (Payment/Expense/Loan Disbursement)
            is_receipt = (t_type == 'CREDIT')
            is_payment = (t_type == 'DEBIT')

            # Detect Cash vs Bank (Handles Hindi characters in mode)
            is_cash_mode = 'cash' in m_lower or 'रोकड़' in m_lower

            change = amt if is_receipt else -amt

            if d_obj < sd:
                if is_cash_mode:
                    op_cash += change
                else:
                    op_bank += change
            elif d_obj <= ed:
                # Initialize starting point for the report range
                if not rows_html:
                    cur_cash, cur_bank = op_cash, op_bank

                c_r, c_p, b_r, b_p = 0.0, 0.0, 0.0, 0.0

                if is_cash_mode:
                    if is_receipt:
                        c_r = amt
                    else:
                        c_p = amt
                    cur_cash += (c_r - c_p)
                else:
                    if is_receipt:
                        b_r = amt
                    else:
                        b_p = amt
                    cur_bank += (b_r - b_p)

                rows_html += f"""
                <tr>
                    <td>{d_obj.toString('dd-MM-yyyy')}</td>
                    <td><b>{head}</b><br><small>{desc}</small></td>
                    <td align='right'>{c_r:,.2f}</td><td align='right'>{c_p:,.2f}</td>
                    <td align='right'>{b_r:,.2f}</td><td align='right'>{b_p:,.2f}</td>
                    <td align='right'><b>{(cur_cash + cur_bank):,.2f}</b></td>
                </tr>"""

        # Final balances for the footer
        if not rows_html: cur_cash, cur_bank = op_cash, op_bank

        html = f"""
        <html><head><style>
            body {{ font-family: 'Arial'; }}
            table {{ width: 100%; border-collapse: collapse; }}
            th, td {{ border: 1px solid black; padding: 6px; font-size: 12px; }}
            th {{ background-color: #f2f2f2; }}
            .total-row {{ background-color: #eee; font-weight: bold; }}
        </style></head>
        <body>
            <h2 align='center'>हाटकेश्वर बचत व साख सहकारी समिति लि. बांसवाड़ा</h2>
            <h3 align='center'>रोकड व बैंक बही (CASH & BANK BOOK)</h3>
            <p align='center'>Period: {sd.toString('dd-MM-yyyy')} to {ed.toString('dd-MM-yyyy')}</p>
            <table>
                <thead>
                    <tr>
                        <th rowspan='2'>Date</th><th rowspan='2'>Particulars</th>
                        <th colspan='2'>Cash (रोकड)</th><th colspan='2'>Bank (बैंक)</th><th rowspan='2'>Balance</th>
                    </tr>
                    <tr><th>Receipt (DR)</th><th>Payment (CR)</th><th>Receipt (DR)</th><th>Payment (CR)</th></tr>
                </thead>
                <tr class='total-row'>
                    <td>{sd.toString('dd-MM-yyyy')}</td><td>OPENING BALANCE</td>
                    <td align='right'>{op_cash:,.2f}</td><td>-</td><td align='right'>{op_bank:,.2f}</td><td>-</td>
                    <td align='right'>{(op_cash + op_bank):,.2f}</td>
                </tr>
                {rows_html}
                <tr class='total-row'>
                    <td colspan='2' align='right'>CLOSING BALANCE</td>
                    <td colspan='2' align='center'>Cash: {cur_cash:,.2f}</td>
                    <td colspan='2' align='center'>Bank: {cur_bank:,.2f}</td>
                    <td align='right'>{(cur_cash + cur_bank):,.2f}</td>
                </tr>
            </table>
        </body></html>"""

        self._preview_and_save(html, "Cash Book", "CashBankBook")

    def generate_trial_balance(self):
        dlg = DateRangeDialog(self, "Trial Balance")
        if not dlg.exec(): return
        sd, ed = dlg.start_date.date().toString("yyyy-MM-dd"), dlg.end_date.date().toString("yyyy-MM-dd")
        cursor = self.db.conn.cursor()
        cursor.execute("""
            SELECT COALESCE(h.head_name_hi, h.head_name_en), 
            SUM(CASE WHEN l.type='DEBIT' THEN l.amount ELSE 0 END) as dr, 
            SUM(CASE WHEN l.type='CREDIT' THEN l.amount ELSE 0 END) as cr 
            FROM account_heads h JOIN ledger l ON h.head_id = l.account_head 
            WHERE l.date BETWEEN ? AND ? GROUP BY h.head_id HAVING dr != cr
        """, (sd, ed))
        rows, t_dr, t_cr = "", 0, 0
        for name, dr, cr in cursor.fetchall():
            net_dr = max(0, dr - cr);
            net_cr = max(0, cr - dr)
            if net_dr == 0 and net_cr == 0: continue
            rows += f"<tr><td>{name}</td><td class='amt'>{net_dr:,.2f}</td><td class='amt'>{net_cr:,.2f}</td></tr>"
            t_dr += net_dr;
            t_cr += net_cr

        # Suspense Logic
        diff = t_dr - t_cr
        if diff != 0:
            rows += f"<tr style='color:red;'><td>Difference in Suspense</td><td class='amt'>{max(0, -diff):,.2f}</td><td class='amt'>{max(0, diff):,.2f}</td></tr>"
            t_dr += max(0, -diff);
            t_cr += max(0, diff)

        html = self._get_styles() + self._get_bilingual_header("ट्रायल बैलेंस (TRIAL BALANCE)", sd, ed) + \
               f"<table><tr><th>Account Head</th><th>Debit (₹)</th><th>Credit (₹)</th></tr>{rows}<tr class='total-row'><td>Grand Total</td><td class='amt'>{t_dr:,.2f}</td><td class='amt'>{t_cr:,.2f}</td></tr></table>"
        self._preview_and_save(html, "Trial Balance", "TrialBalance")

    def generate_profit_loss(self):
        dlg = DateRangeDialog(self, "Profit & Loss")
        if not dlg.exec(): return
        sd, ed = dlg.start_date.date().toString("yyyy-MM-dd"), dlg.end_date.date().toString("yyyy-MM-dd")
        cursor = self.db.conn.cursor()
        cursor.execute(
            "SELECT COALESCE(h.head_name_hi, h.head_name_en), h.category, SUM(l.amount) FROM account_heads h JOIN ledger l ON h.head_id = l.account_head WHERE l.date BETWEEN ? AND ? AND h.category IN ('Income', 'Expense') GROUP BY h.head_id",
            (sd, ed))
        data = cursor.fetchall()
        exps = [[r[0], r[2]] for r in data if r[1] == 'Expense'];
        incs = [[r[0], r[2]] for r in data if r[1] == 'Income']
        t_e, t_i = sum(x[1] for x in exps), sum(x[1] for x in incs)
        comb = ""
        for i in range(max(len(exps), len(incs))):
            en, ea = exps[i] if i < len(exps) else ("", 0)
            inm, ia = incs[i] if i < len(incs) else ("", 0)
            ea_s, ia_s = (f"{x:,.2f}" if x > 0 else "" for x in [ea, ia])
            comb += f"<tr><td>{en}</td><td class='amt'>{ea_s}</td><td>{inm}</td><td class='amt'>{ia_s}</td></tr>"
        html = self._get_styles() + self._get_bilingual_header("लाभ-हानि (PROFIT & LOSS)", sd,
                                                               ed) + f"<table><tr><th>Expense</th><th>Amt</th><th>Income</th><th>Amt</th></tr>{comb}<tr class='total-row'><td>Net Profit</td><td class='amt'>{max(0, t_i - t_e):,.2f}</td><td>Total</td><td class='amt'>{max(t_i, t_e):,.2f}</td></tr></table>"
        self._preview_and_save(html, "Profit Loss", "ProfitLoss")

    def generate_balance_sheet(self):
        dlg = DateRangeDialog(self, "Balance Sheet")
        if not dlg.exec(): return
        ed = dlg.end_date.date().toString("yyyy-MM-dd")
        cursor = self.db.conn.cursor()
        cursor.execute("""
            SELECT COALESCE(h.head_name_hi, h.head_name_en), h.category, 
            SUM(CASE WHEN l.type='DEBIT' THEN l.amount ELSE -l.amount END) 
            FROM account_heads h JOIN ledger l ON h.head_id = l.account_head 
            WHERE l.date <= ? AND h.category IN ('Asset', 'Liability') GROUP BY h.head_id
        """, (ed,))
        data = cursor.fetchall()
        libs = [[r[0], abs(r[2])] for r in data if r[1] == 'Liability' and r[2] != 0]
        asts = [[r[0], abs(r[2])] for r in data if r[1] == 'Asset' and r[2] != 0]
        t_l, t_a = sum(x[1] for x in libs), sum(x[1] for x in asts)
        comb = ""
        for i in range(max(len(libs), len(asts))):
            ln, la = libs[i] if i < len(libs) else ("", 0)
            an, aa = asts[i] if i < len(asts) else ("", 0)
            la_s, aa_s = (f"{x:,.2f}" if x > 0 else "" for x in [la, aa])
            comb += f"<tr><td>{ln}</td><td class='amt'>{la_s}</td><td>{an}</td><td class='amt'>{aa_s}</td></tr>"

        html = self._get_styles() + self._get_bilingual_header("तुलन पत्र (BALANCE SHEET)", "Establishment", ed) + \
               f"<table><tr><th>Liabilities</th><th>Amount</th><th>Assets</th><th>Amount</th></tr>{comb}<tr class='total-row'><td>TOTAL</td><td class='amt'>{t_l:,.2f}</td><td>TOTAL</td><td class='amt'>{t_a:,.2f}</td></tr></table>"
        self._preview_and_save(html, "Balance Sheet", "BalanceSheet")

    def generate_monthly_report(self):
        """Monthly Progress Report with key indicators"""
        dlg = DateRangeDialog(self, "Monthly Progress")
        if not dlg.exec(): return
        sd, ed = dlg.start_date.date().toString("yyyy-MM-dd"), dlg.end_date.date().toString("yyyy-MM-dd")
        cursor = self.db.conn.cursor()

        # 1. Total Members
        cursor.execute("SELECT COUNT(*) FROM members")
        members = cursor.fetchone()[0]

        # 2. Deposits & Loans Summary
        cursor.execute("""
            SELECT h.category, SUM(CASE WHEN l.type='DEBIT' THEN l.amount ELSE -l.amount END)
            FROM account_heads h JOIN ledger l ON h.head_id = l.account_head
            WHERE l.date <= ? GROUP BY h.category
        """, (ed,))
        cats = dict(cursor.fetchall())

        html = self._get_styles() + self._get_bilingual_header("मासिक प्रगति रिपोर्ट (MONTHLY PROGRESS)", sd, ed) + f"""
            <h3>Key Progress Indicators:</h3>
            <table>
                <tr><td>Total Members</td><td class='amt'>{members}</td></tr>
                <tr><td>Total Assets</td><td class='amt'>{abs(cats.get('Asset', 0)):,.2f}</td></tr>
                <tr><td>Total Liabilities</td><td class='amt'>{abs(cats.get('Liability', 0)):,.2f}</td></tr>
                <tr><td>Month's Income</td><td class='amt'>{abs(cats.get('Income', 0)):,.2f}</td></tr>
                <tr><td>Month's Expense</td><td class='amt'>{abs(cats.get('Expense', 0)):,.2f}</td></tr>
            </table>
        """
        self._preview_and_save(html, "Monthly Progress", "MonthlyProgress")

    def generate_passbook(self):
        """Standard Passbook print with Dr/Cr/Balance columns"""
        hid, mid, name, period = self._get_member_and_period("Passbook Print")
        if not hid: return
        sd, ed = period
        cursor = self.db.conn.cursor()
        cursor.execute(
            "SELECT date, description, amount, type FROM ledger WHERE account_head=? AND date <= ? ORDER BY date ASC",
            (hid, ed))
        rows, bal = "", 0
        for dt, ds, am, ty in cursor.fetchall():
            dr, cr = (am, 0) if ty == 'DEBIT' else (0, am)
            bal += (cr - dr)
            if dt >= sd:
                rows += f"<tr><td>{dt}</td><td>{ds}</td><td class='amt'>{dr:,.2f}</td><td class='amt'>{cr:,.2f}</td><td class='amt'>{bal:,.2f}</td></tr>"

        html = self._get_styles() + self._get_bilingual_header("पासबुक प्रिंट (MEMBER PASSBOOK)", sd, ed, name, mid) + \
               f"<table><tr><th>Date</th><th>Particulars</th><th>Debit</th><th>Credit</th><th>Balance</th></tr>{rows}</table>"
        self._preview_and_save(html, "Passbook", f"Passbook_{mid}")

    def generate_subscription_ledger(self):
        member = self._get_member_info()
        if not member: return
        mid, mname, m_head = member

        dlg = DateRangeDialog(self, "Subscription Ledger")
        if not dlg.exec(): return
        sd, ed = dlg.start_date.date().toString("yyyy-MM-dd"), dlg.end_date.date().toString("yyyy-MM-dd")

        cursor = self.db.conn.cursor()
        # Fetching by member_id specifically from the ledger
        cursor.execute("""
            SELECT l.date, l.description, l.amount, l.type 
            FROM ledger l 
            JOIN account_heads h ON l.account_head = h.head_id
            WHERE l.member_id = ? AND (h.head_name_en LIKE '%Subscription%' OR h.head_name_hi LIKE '%अमानत%')
            AND l.date BETWEEN ? AND ? ORDER BY l.date ASC
        """, (mid, sd, ed))

        rows, bal = "", 0
        for dt, ds, am, ty in cursor.fetchall():
            bal += am if ty == 'CREDIT' else -am
            rows += f"<tr><td>{dt}</td><td>{ds}</td><td class='amt'>{am:,.2f}</td><td class='amt'>{bal:,.2f}</td></tr>"

        header = self._get_bilingual_header("सदस्य अमानत (SUBSCRIPTION)", sd, ed, mname, f"HSB-{mid}")
        html = self._get_styles() + header + f"""
            <table>
                <tr><th>Date</th><th>Particulars</th><th>Amount (Cr)</th><th>Balance</th></tr>
                {rows if rows else "<tr><td colspan='4' align='center'>No data found for this period</td></tr>"}
            </table>"""
        self._preview_and_save(html, "Subscription", f"Sub_{mid}")

    def generate_loan_statement(self):
        member = self._get_member_info()
        if not member: return
        mid, mname, _ = member

        dlg = DateRangeDialog(self, "Loan Statement")
        if not dlg.exec(): return
        sd, ed = dlg.start_date.date().toString("yyyy-MM-dd"), dlg.end_date.date().toString("yyyy-MM-dd")

        cursor = self.db.conn.cursor()
        # Fetching loan transactions (Principal and Interest)
        cursor.execute("""
            SELECT l.date, h.head_name_hi, l.amount, l.type 
            FROM ledger l 
            JOIN account_heads h ON l.account_head = h.head_id
            WHERE l.member_id = ? AND (h.head_name_en LIKE '%Loan%' OR h.head_name_hi LIKE '%ऋण%')
            ORDER BY l.date ASC
        """, (mid,))

        rows, bal = "", 0
        for dt, head, am, ty in cursor.fetchall():
            # Loans: Debit increases balance, Credit decreases it
            bal += am if ty == 'DEBIT' else -am
            rows += f"<tr><td>{dt}</td><td>{head}</td><td class='amt'>{'0.00' if ty == 'CREDIT' else am:,.2f}</td><td class='amt'>{'0.00' if ty == 'DEBIT' else am:,.2f}</td><td class='amt'>{bal:,.2f}</td></tr>"

        header = self._get_bilingual_header("ऋण खाता (LOAN STATEMENT)", sd, ed, mname, f"HSB-{mid}")
        html = self._get_styles() + header + f"""
            <table>
                <tr><th>Date</th><th>Type</th><th>Disbursed (Dr)</th><th>Paid (Cr)</th><th>Balance</th></tr>
                {rows if rows else "<tr><td colspan='5' align='center'>No transactions found</td></tr>"}
            </table>"""
        self._preview_and_save(html, "Loan", f"Loan_{mid}")

    def generate_share_register(self):
        """Generates the Member Share Register with full HSB-ID and Name display"""
        member = self._get_member_info()
        if not member:
            return

        mid, mname, _ = member
        dlg = DateRangeDialog(self, "Share Register")
        if not dlg.exec():
            return

        sd, ed = dlg.start_date.date().toString("yyyy-MM-dd"), dlg.end_date.date().toString("yyyy-MM-dd")
        cursor = self.db.conn.cursor()

        # 1. Calculate Opening Balance (Total shares held before start date)
        # We look for heads containing 'Share' or 'हिस्सा' linked to this member
        cursor.execute("""
            SELECT SUM(CASE WHEN l.type='CREDIT' THEN l.amount ELSE -l.amount END) 
            FROM ledger l 
            JOIN account_heads h ON l.account_head = h.head_id
            WHERE l.member_id = ? 
            AND (h.head_name_en LIKE '%Share%' OR h.head_name_hi LIKE '%हिस्सा%')
            AND l.date < ?
        """, (mid, sd))
        op_bal = cursor.fetchone()[0] or 0.0

        # 2. Fetch Transactions for the period
        cursor.execute("""
            SELECT l.date, l.description, l.amount, l.type 
            FROM ledger l 
            JOIN account_heads h ON l.account_head = h.head_id
            WHERE l.member_id = ? 
            AND (h.head_name_en LIKE '%Share%' OR h.head_name_hi LIKE '%हिस्सा%')
            AND l.date BETWEEN ? AND ? 
            ORDER BY l.date ASC
        """, (mid, sd, ed))

        rows, current_bal = "", op_bal
        transactions = cursor.fetchall()

        for dt, desc, amt, t_type in transactions:
            # Credit increases share capital, Debit (withdrawal/transfer) decreases it
            change = amt if t_type == 'CREDIT' else -amt
            current_bal += change

            rows += f"""
                <tr>
                    <td>{dt}</td>
                    <td>{desc}</td>
                    <td class='amt'>{'0.00' if t_type == 'DEBIT' else amt:,.2f}</td>
                    <td class='amt'>{'0.00' if t_type == 'CREDIT' else amt:,.2f}</td>
                    <td class='amt'>{current_bal:,.2f}</td>
                </tr>
            """

        # 3. Generate HTML
        header_html = self._get_bilingual_header("हिस्सा रजिस्टर (SHARE REGISTER)", sd, ed, mname, f"HSB-{mid}")

        html = self._get_styles() + header_html + f"""
            <table>
                <tr>
                    <th>Date (दिनांक)</th>
                    <th>Particulars (विवरण)</th>
                    <th>Issue/Credit (₹)</th>
                    <th>Withdrawal/Dr (₹)</th>
                    <th>Total Shares (कुल हिस्सा)</th>
                </tr>
                <tr class='total-row'>
                    <td>{sd}</td>
                    <td>OPENING BALANCE</td>
                    <td>-</td>
                    <td>-</td>
                    <td class='amt'>{op_bal:,.2f}</td>
                </tr>
                {rows if rows else "<tr><td colspan='5' align='center'>No share transactions in this period</td></tr>"}
                <tr class='total-row'>
                    <td colspan='4' align='right'>CLOSING BALANCE AS ON {ed}</td>
                    <td class='amt'>{current_bal:,.2f}</td>
                </tr>
            </table>
        """

        self._preview_and_save(html, "Share Register", f"Share_HSB_{mid}")
    def generate_fixed_assets(self):
        dlg = DateRangeDialog(self, "Fixed Assets")
        if not dlg.exec(): return
        sd, ed = dlg.start_date.date().toString("yyyy-MM-dd"), dlg.end_date.date().toString("yyyy-MM-dd")
        cursor = self.db.conn.cursor()
        cursor.execute(
            "SELECT head_id, COALESCE(head_name_hi, head_name_en) FROM account_heads WHERE head_id IN (413, 414, 415)")
        rows = ""
        for hid, nm in cursor.fetchall():
            cursor.execute(
                "SELECT SUM(CASE WHEN type='DEBIT' THEN amount ELSE -amount END) FROM ledger WHERE account_head=? AND date < ?",
                (hid, sd))
            op = cursor.fetchone()[0] or 0.0
            cursor.execute(
                "SELECT SUM(amount) FROM ledger WHERE account_head=? AND type='DEBIT' AND date BETWEEN ? AND ?",
                (hid, sd, ed))
            add = cursor.fetchone()[0] or 0.0
            cursor.execute(
                "SELECT SUM(amount) FROM ledger WHERE account_head=? AND type='CREDIT' AND date BETWEEN ? AND ?",
                (hid, sd, ed))
            dep = cursor.fetchone()[0] or 0.0
            rows += f"<tr><td>{nm}</td><td class='amt'>{op:,.2f}</td><td class='amt'>{add:,.2f}</td><td class='amt'>{dep:,.2f}</td><td class='amt'>{(op + add - dep):,.2f}</td></tr>"
        html = self._get_styles() + self._get_bilingual_header("अचल संपत्ति (FIXED ASSETS)", sd,
                                                               ed) + f"<table><tr><th>Asset</th><th>Opening</th><th>Add</th><th>Dep.</th><th>Closing</th></tr>{rows}</table>"
        self._preview_and_save(html, "Fixed Assets", "FixedAssets")