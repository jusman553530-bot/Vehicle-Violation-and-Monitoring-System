from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QFrame, QLineEdit, QSizePolicy, QMessageBox
)
from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtCore import Qt
import os


class StaffLoginView(QFrame):
    def __init__(self):
        super().__init__()

        self.setFixedSize(420, 350)
        self.setSizePolicy(QSizePolicy.Policy.Fixed, QSizePolicy.Policy.Fixed)
        self.setStyleSheet("""
            QFrame {
                background-color: #D6DCE3;
                border-radius: 15px;
                border: 2px solid #152238;
            }
        """)

        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Icon
        icon = QLabel()
        # Get the correct path - admin_icon.png is in View/icons folder
        icon_path = os.path.join("View", "icons", "stafff.png")
        pix = QPixmap(icon_path).scaled(100, 100, Qt.AspectRatioMode.KeepAspectRatio)
        icon.setPixmap(pix)
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Role label
        role_label = QLabel("STAFF")
        role_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        role_label.setStyleSheet("""
            color: #152238;
            font-weight: bold;
            font-size: 16px;
            border: 2px solid #152238;
            border-radius: 15px;
            padding: 5px;
        """)

        # Username field
        u_label = QLabel("Username")
        u_label.setStyleSheet("color: #152238; font-size: 15px; border: none")
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter your username")
        self.username_input.setStyleSheet("""
            padding: 10px;
            border: 1px solid #152238;
            border-radius: 8px;
            background-color: white;
            color: #152238;
        """)

        # Password field
        p_label = QLabel("Password")
        p_label.setStyleSheet("color: #152238; font-size: 15px; border: none")
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Enter your password")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.password_input.setStyleSheet("""
            padding: 10px;
            border-radius: 8px;
            border: 1px solid #152238;
            background-color: white;
            color: #152238;
        """)

        # Buttons
        btn_layout = QHBoxLayout()
        self.back_btn = QPushButton("Back")
        self.back_btn.setStyleSheet("""
            QPushButton {
                background-color: transparent;
                color: #152238;
                border: 2px solid #152238;
                border-radius: 10px;
                padding: 8px;
            }
        """)

        self.login_btn = QPushButton("Login")
        self.login_btn.setStyleSheet("""
            QPushButton {
                background-color: #152238;
                color: white;
                border-radius: 10px;
                padding: 8px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #021939;
            }
        """)

        btn_layout.addWidget(self.back_btn)
        btn_layout.addWidget(self.login_btn)

        # Add widgets to layout
        layout.addWidget(icon)
        layout.addWidget(role_label)
        layout.addSpacing(10)
        layout.addWidget(u_label)
        layout.addWidget(self.username_input)
        layout.addWidget(p_label)
        layout.addWidget(self.password_input)
        layout.addLayout(btn_layout)

        self.setLayout(layout)

    # ================ GETTER METHODS ================
    def get_login_credentials(self):
        """Get username and password from form"""
        return {
            "username": self.username_input.text(),
            "password": self.password_input.text()
        }

    def clear_form(self):
        """Clear the login form"""
        self.username_input.clear()
        self.password_input.clear()

    def focus_username(self):
        """Set focus to username field"""
        self.username_input.setFocus()

    def focus_password(self):
        """Set focus to password field"""
        self.password_input.setFocus()

    # ================ MESSAGE METHODS ================
    def show_error(self, title, message):
        """Show error message"""
        QMessageBox.warning(self, title, message)

    def show_db_error(self, error):
        """Show database error"""
        QMessageBox.critical(self, "Database Error", f"Error: {str(error)}")

    def show_inactive_account_error(self):
        """Show inactive account error"""
        QMessageBox.warning(self, "Login Failed",
                            "Your account is not active. Please contact administrator.")

    def show_invalid_credentials_error(self):
        """Show invalid credentials error"""
        QMessageBox.warning(self, "Login Failed", "Invalid username or password")