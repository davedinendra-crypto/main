import sys
import traceback
from PyQt6.QtWidgets import (QMainWindow, QApplication, QTabWidget, QWidget, QVBoxLayout, QDialog)
from PyQt6.QtGui import QIcon
from database_manager import DatabaseManager  # Assuming this is in its own file

# --- MODULE IMPORTS ---
from member_module import MemberModule
from accounting_module import AccountingModule
from report_module import ReportModule
from loan_module import LoanModule
from user_module import UserMaintenanceModule
from login_dialog import LoginDialog
from maintenance_module import MaintenanceModule  # <--- New Import


def exception_hook(exctype, value, tb):
    print("--- FATAL ERROR ---")
    print(''.join(traceback.format_exception(exctype, value, tb)))
    sys.exit(1)


sys.excepthook = exception_hook


class App(QMainWindow):
    def __init__(self, role, user):
        super().__init__()
        self.setWindowTitle(f"Society Management System - {user} ({role})")
        self.resize(1100, 750)
        self.db_man = DatabaseManager()

        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        self.layout = QVBoxLayout(self.central_widget)

        self.tabs = QTabWidget()
        self.init_tabs(role)
        self.layout.addWidget(self.tabs)

    def init_tabs(self, role):
        # Business Modules
        self.tabs.addTab(MemberModule(self.db_man), "Members")
        self.tabs.addTab(LoanModule(self.db_man), "Loans")
        self.tabs.addTab(AccountingModule(self.db_man), "Accounting")
        self.tabs.addTab(ReportModule(self.db_man), "Reports")

        # Maintenance Module (New Cleaned Version)
        self.tabs.addTab(MaintenanceModule(self.db_man), "Maintenance")

        # Admin Only
        if role == "Admin":
            self.tabs.addTab(UserMaintenanceModule(self.db_man), "Users")


if __name__ == "__main__":
    app = QApplication(sys.argv)
    db_man = DatabaseManager()
    login = LoginDialog(db_man)

    if login.exec() == QDialog.DialogCode.Accepted:
        window = App(login.current_role, login.current_user)
        window.show()
        sys.exit(app.exec())