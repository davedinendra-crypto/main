import hashlib
from PyQt6.QtWidgets import (QDialog, QVBoxLayout, QLineEdit, QPushButton,
                             QLabel, QMessageBox, QInputDialog, QHBoxLayout)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QAction, QIcon

class LoginDialog(QDialog):
    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager
        self.current_user = None
        self.current_role = None
        self.init_ui()

    def init_ui(self):
        self.setWindowTitle("Society Software Login")
        self.setMinimumWidth(400)
        self.setStyleSheet("background-color: #f5f5f5; font-family: Arial;")

        layout = QVBoxLayout(self)

        # 1. Title
        title_label = QLabel("हाटकेश्वर बचत व साख सहकारी समिति लि. बांसवाड़ा")
        title_label.setStyleSheet("font-size: 18px; font-weight: bold; color: #1a237e; margin-bottom: 10px;")
        title_label.setWordWrap(True)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        # 2. Username
        self.user_in = QLineEdit()
        self.user_in.setPlaceholderText("Username")
        self.user_in.setStyleSheet("padding: 8px; color: black; background: white; border: 1px solid #ccc;")
        layout.addWidget(self.user_in)

        # 3. Password Box with "Eye" Toggle (Bulletproof Layout)
        pass_container = QHBoxLayout()
        pass_container.setSpacing(0)  # Make them touch

        self.pass_in = QLineEdit()
        self.pass_in.setPlaceholderText("Password")
        self.pass_in.setEchoMode(QLineEdit.EchoMode.Password)
        self.pass_in.setStyleSheet("""
            QLineEdit {
                padding: 8px; 
                color: black; 
                background: white; 
                border: 1px solid #ccc;
                border-top-right-radius: 0px;
                border-bottom-right-radius: 0px;
            }
        """)

        self.eye_btn = QPushButton("👁️")
        self.eye_btn.setCheckable(True)
        self.eye_btn.setFixedWidth(45)
        self.eye_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.eye_btn.setStyleSheet("""
            QPushButton {
                background-color: #e0e0e0;
                color: black;
                border: 1px solid #ccc;
                border-left: none;
                font-size: 16px;
                border-top-left-radius: 0px;
                border-bottom-left-radius: 0px;
            }
            QPushButton:hover { background-color: #d5d5d5; }
        """)
        self.eye_btn.clicked.connect(self.toggle_password_visibility)

        pass_container.addWidget(self.pass_in)
        pass_container.addWidget(self.eye_btn)
        layout.addLayout(pass_container)

        # 4. Login Button
        self.login_btn = QPushButton("Access Software")
        self.login_btn.setDefault(True)  # Makes it the primary action for the window
        self.login_btn.setAutoDefault(True)  # Allows it to respond to the Return key
        self.login_btn.clicked.connect(self.check_login)
        self.user_in.returnPressed.connect(self.login_btn.click)
        self.pass_in.returnPressed.connect(self.login_btn.click)
        self.login_btn.setStyleSheet("""
            QPushButton {
                background-color: #1a237e; 
                color: white; 
                padding: 10px; 
                font-weight: bold; 
                margin-top: 10px;
            }
            QPushButton:hover { background-color: #283593; }
        """)
        layout.addWidget(self.login_btn)

        # self.forgot_btn = QPushButton("Forgot Password?")
        # self.forgot_btn.setStyleSheet("color: blue; border: none; background: none; text-decoration: underline;")
        # self.forgot_btn.clicked.connect(self.handle_forgot_password)
        # layout.addWidget(self.forgot_btn)

    def toggle_password_visibility(self):
        if self.eye_btn.isChecked():
            self.pass_in.setEchoMode(QLineEdit.EchoMode.Normal)
            self.eye_btn.setText("🔒")
        else:
            self.pass_in.setEchoMode(QLineEdit.EchoMode.Password)
            self.eye_btn.setText("👁️")

    def check_login(self):
        user = self.user_in.text()
        pwd = self.pass_in.text()

        hashed_attempt = hashlib.sha256(pwd.encode()).hexdigest()

        try:
            cursor = self.db.conn.cursor()
            cursor.execute("""
                SELECT username, role, must_change_pwd 
                FROM users 
                WHERE username=? AND password=?
            """, (user, hashed_attempt))

            result = cursor.fetchone()

            if result:
                self.current_user = result[0]
                self.current_role = result[1]
                must_change = result[2]

                if must_change == 1:
                    self.handle_forced_password_change(user)
                else:
                    self.accept()
            else:
                msg = QMessageBox(self)
                msg.setWindowTitle("Access Denied")
                msg.setIcon(QMessageBox.Icon.Critical)
                msg.setText("Invalid Username or Password.")
                msg.setStyleSheet("QLabel{ color: black; }")
                btn = msg.addButton("Retry", QMessageBox.ButtonRole.AcceptRole)
                btn.setStyleSheet("background-color: #c62828; color: white; font-weight: bold; min-width: 80px;")
                msg.exec()
        except Exception as e:
            QMessageBox.critical(self, "System Error", f"Database error: {e}")

    def handle_forced_password_change(self, username):
        msg = QMessageBox(self)
        msg.setWindowTitle("Security Update Required")
        msg.setText("This is your first login. You must set a NEW Robust Password.")
        msg.setStyleSheet("QLabel{ color: black; }")
        btn = msg.addButton("Proceed", QMessageBox.ButtonRole.AcceptRole)
        btn.setStyleSheet("background-color: #1a237e; color: white; font-weight: bold; min-width: 80px;")
        msg.exec()

        new_pwd, ok = QInputDialog.getText(self, "Security Laws",
                                           "New Password (8+ Chars, 1 Upper, 1 Number):",
                                           QLineEdit.EchoMode.Password)

        if ok and new_pwd:
            from user_module import UserMaintenanceModule
            checker = UserMaintenanceModule(self.db)

            if checker.update_password(username, new_pwd):
                QMessageBox.information(self, "Success",
                                        "Password updated! Please login again with your new credentials.")
                self.pass_in.clear()
            else:
                pass
        else:
            QMessageBox.warning(self, "Cancelled", "Password change is mandatory for system access.")