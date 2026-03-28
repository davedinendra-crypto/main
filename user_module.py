import re
import hashlib
from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QFormLayout, QLineEdit,
                             QPushButton, QTableWidget, QTableWidgetItem, QHeaderView,
                             QComboBox, QLabel, QFrame, QMessageBox, QInputDialog)
from PyQt6.QtCore import Qt
from PyQt6.QtGui import QColor, QFont


class UserMaintenanceModule(QWidget):
    def __init__(self, db_manager):
        super().__init__()
        self.db = db_manager
        self.main_window = None
        self.init_ui()

    def init_ui(self):
        self.setStyleSheet("""
            QWidget { background-color: #f0f2f5; }
            QFrame#user_panel {
                background-color: #ffffff;
                border: 2px solid #3f51b5;
                border-radius: 10px;
            }
            QLabel { color: #1a237e; font-weight: bold; }
            QLineEdit, QComboBox {
                border: 1px solid #c5cae9;
                border-radius: 4px;
                padding: 6px;
                background: white;
                color: black;
            }
            QPushButton {
                background-color: #3f51b5;
                color: white;
                font-weight: bold;
                border-radius: 5px;
                padding: 10px;
            }
            QPushButton:hover { background-color: #283593; }
            QTableWidget { background-color: white; color: black; }
        """)

        layout = QVBoxLayout(self)

        # --- USER ENTRY PANEL ---
        user_panel = QFrame()
        user_panel.setObjectName("user_panel")
        panel_layout = QVBoxLayout(user_panel)

        title = QLabel("🛡️ ADMIN: USER ACCESS CONTROL")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("font-size: 16px; margin-bottom: 5px; border: none;")
        panel_layout.addWidget(title)

        form = QFormLayout()
        self.u_name = QLineEdit()
        self.u_role = QComboBox()
        self.u_role.addItems(["Admin", "Operator"])

        form.addRow("Username:", self.u_name)
        form.addRow("Role:", self.u_role)
        panel_layout.addLayout(form)

        info_lbl = QLabel("Note: New users get password 'ChangeMe123' and must change it on first login.")
        info_lbl.setStyleSheet("color: #555; font-weight: normal; font-size: 11px;")
        panel_layout.addWidget(info_lbl)

        self.btn_add = QPushButton("➕ Create Restricted User Account")
        self.btn_add.clicked.connect(self.add_user)
        panel_layout.addWidget(self.btn_add)

        layout.addWidget(user_panel)

        # --- USER TABLE ---
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["ID", "Username", "Role", "Actions"])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.table)

        self.refresh_users()

    def validate_password_strength(self, password):
        """Laws: 8+ chars, 1 Uppercase, 1 Number"""
        if len(password) < 8: return False
        if not re.search(r"[A-Z]", password): return False
        if not re.search(r"[0-9]", password): return False
        return True

    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()

    def refresh_users(self):
        try:
            cursor = self.db.conn.cursor()
            cursor.execute("SELECT id, username, role FROM users")
            rows = cursor.fetchall()
            self.table.setRowCount(0)

            for row in rows:
                idx = self.table.rowCount()
                self.table.insertRow(idx)

                # Set ID, Name, Role
                for i in range(3):
                    item = QTableWidgetItem(str(row[i]))
                    item.setForeground(Qt.GlobalColor.black)
                    self.table.setItem(idx, i, item)

                # Action Buttons Container
                btn_widget = QWidget()
                btn_layout = QHBoxLayout(btn_widget)
                btn_layout.setContentsMargins(2, 2, 2, 2)

                # 1. RESET BUTTON (The code that caused the error is now safely inside here)
                reset_btn = QPushButton("Reset Pwd")
                reset_btn.setStyleSheet("background-color: #f39c12; color: white; padding: 4px; font-size: 10px;")
                reset_btn.clicked.connect(lambda _, u=row[1]: self.reset_user_password(u))

                # 2. DELETE BUTTON
                del_btn = QPushButton("Delete")
                del_btn.setStyleSheet("background-color: #d32f2f; color: white; padding: 4px; font-size: 10px;")
                del_btn.clicked.connect(lambda _, uid=row[0], uname=row[1]: self.delete_user(uid, uname))

                btn_layout.addWidget(reset_btn)
                btn_layout.addWidget(del_btn)
                self.table.setCellWidget(idx, 3, btn_widget)

        except Exception as e:
            print(f"Table Refresh Error: {e}")

    def reset_user_password(self, username):
        """Resets a user to default password and forces change."""
        confirm = QMessageBox.question(self, "Confirm Reset", f"Reset password for {username} to 'ChangeMe123'?")
        if confirm == QMessageBox.StandardButton.Yes:
            default_hashed = self.hash_password("ChangeMe123")
            cursor = self.db.conn.cursor()
            cursor.execute("UPDATE users SET password=?, must_change_pwd=1 WHERE username=?",
                           (default_hashed, username))
            self.db.conn.commit()

            if self.main_window:
                self.main_window.log_action("PWD_RESET", f"Admin reset password for user: {username}")

            QMessageBox.information(self, "Done", "Password reset to default. User must change it at next login.")

    def update_password(self, username, new_password):
        """Used by Login Dialog to set the permanent robust password."""
        if not self.validate_password_strength(new_password):
            msg = QMessageBox(self)
            msg.setText("Password too weak!\n- 8+ Characters\n- 1 Uppercase (A-Z)\n- 1 Number (0-9)")
            msg.setStyleSheet("QLabel{color: black;}")
            msg.exec()
            return False

        hashed = self.hash_password(new_password)
        cursor = self.db.conn.cursor()
        cursor.execute("UPDATE users SET password=?, must_change_pwd=0 WHERE username=?", (hashed, username))
        self.db.conn.commit()
        return True

    def add_user(self):
        name = self.u_name.text().strip()
        role = self.u_role.currentText()
        if not name: return

        try:
            hashed = self.hash_password("ChangeMe123")
            cursor = self.db.conn.cursor()
            cursor.execute("INSERT INTO users (username, password, role, must_change_pwd) VALUES (?, ?, ?, 1)",
                           (name, hashed, role))
            self.db.conn.commit()
            if self.main_window:
                self.main_window.log_action("USER_CREATED", f"Created {role}: {name}")
            self.u_name.clear()
            self.refresh_users()
            QMessageBox.information(self, "Success", "User account created successfully.")
        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to add user: {e}")

    def delete_user(self, user_id, username):
        if username == "admin": return
        if QMessageBox.question(self, "Confirm", f"Delete user {username}?") == QMessageBox.StandardButton.Yes:
            cursor = self.db.conn.cursor()
            cursor.execute("DELETE FROM users WHERE id = ?", (user_id,))
            self.db.conn.commit()
            self.refresh_users()