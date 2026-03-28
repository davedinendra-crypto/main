from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QDateEdit, QHBoxLayout, QPushButton
from PyQt6.QtCore import QDate

class DateSelectionDialog(QDialog):
    def __init__(self, parent=None, title="Select Period"):
        super().__init__(parent)
        self.setWindowTitle(title)
        self.setMinimumWidth(300)
        layout = QVBoxLayout(self)

        self.label1 = QLabel("Start Date:")
        self.start_date = QDateEdit(QDate.currentDate().addYears(-1))
        self.start_date.setCalendarPopup(True)
        self.start_date.setDisplayFormat("dd/MM/yyyy")

        self.label2 = QLabel("End Date / Credit Date:")
        self.end_date = QDateEdit(QDate.currentDate())
        self.end_date.setCalendarPopup(True)
        self.end_date.setDisplayFormat("dd/MM/yyyy")

        btn_layout = QHBoxLayout()
        self.btn_ok = QPushButton("✅ Proceed")
        self.btn_ok.setStyleSheet("background-color: #2e7d32; color: white; padding: 5px;")
        self.btn_cancel = QPushButton("❌ Cancel")
        self.btn_cancel.setStyleSheet("background-color: #c62828; color: white; padding: 5px;")

        self.btn_ok.clicked.connect(self.accept)
        self.btn_cancel.clicked.connect(self.reject)

        layout.addWidget(self.label1)
        layout.addWidget(self.start_date)
        layout.addWidget(self.label2)
        layout.addWidget(self.end_date)
        btn_layout.addWidget(self.btn_ok)
        btn_layout.addWidget(self.btn_cancel)
        layout.addLayout(btn_layout)

    def get_dates(self):
        """Helper to return dates as ISO strings."""
        return (self.start_date.date().toString("yyyy-MM-dd"),
                self.end_date.date().toString("yyyy-MM-dd"))