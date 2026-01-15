# View/admin_login_view.py - ONLY ICON PATH FIXED
from PyQt6.QtWidgets import (
    QFrame, QLabel, QPushButton, QLineEdit,
    QVBoxLayout, QHBoxLayout
)
from PyQt6.QtGui import QPixmap, QFont
from PyQt6.QtCore import Qt
import os


class AdminLoginFormView(QFrame):
    def __init__(self):
        super().__init__()
        self.setup_ui()

    def setup_ui(self):
        self.setFixedSize(420, 350)
        self.setStyleSheet("""
            QFrame {
                background-color: #D6DCE3;
                border-radius: 15px;
                border: 2px solid #152238;
            }
        """)

        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignmentFlag.AlignTop)

        # Icon - ONLY THIS LINE CHANGED
        icon = QLabel()
        # Get the correct path - admin_icon.png is in View/icons folder
        icon_path = os.path.join("View", "icons", "admin_icon.png")
        pix = QPixmap(icon_path).scaled(100, 100, Qt.AspectRatioMode.KeepAspectRatio)
        icon.setPixmap(pix)
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # Role Label
        role_label = QLabel("ADMIN")
        role_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        role_label.setStyleSheet("""
            color: #152238;
            font-weight: bold;
            font-size: 16px;
            border: 2px solid #152238;
            border-radius: 15px;
            padding: 5px;
        """)

        # Username Field
        u_label = QLabel("Username")
        u_label.setStyleSheet("color: #152238; font-size: 15px; border: none")
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Enter your username")
        self.username_input.setStyleSheet("""
            padding: 10px;
            border-radius: 8px;
            border: 1px solid #152238;
            background-color: white;
            color: #152238;
        """)

        # Password Field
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
        self.btn_layout = QHBoxLayout()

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

        self.btn_layout.addWidget(self.back_btn)
        self.btn_layout.addWidget(self.login_btn)

        layout.addWidget(icon)
        layout.addWidget(role_label)
        layout.addSpacing(10)
        layout.addWidget(u_label)
        layout.addWidget(self.username_input)
        layout.addWidget(p_label)
        layout.addWidget(self.password_input)
        layout.addLayout(self.btn_layout)

        self.setLayout(layout)

    def get_login_data(self):
        return {
            "username": self.username_input.text().strip(),
            "password": self.password_input.text().strip()
        }

    def clear_form(self):
        self.username_input.clear()
        self.password_input.clear()

    def set_username_focus(self):
        """Set focus to username field"""
        self.username_input.setFocus()

    def set_password_focus(self):
        """Set focus to password field"""
        self.password_input.setFocus()
    def show_error_style(self, field: str = None):
        """Highlight field with error style"""
        if field == "username":
            self.username_input.setStyleSheet("""
                QLineEdit#UsernameInput {
                    padding: 12px 15px;
                    border-radius: 10px;
                    border: 2px solid #FF0000;
                    background-color: #FFF5F5;
                    color: #152238;
                    font-size: 14px;
                }
            """)
        elif field == "password":
            self.password_input.setStyleSheet("""
                QLineEdit#PasswordInput {
                    padding: 12px 15px;
                    border-radius: 10px;
                    border: 2px solid #FF0000;
                    background-color: #FFF5F5;
                    color: #152238;
                    font-size: 14px;
                }
            """)

    def clear_error_style(self):
        """Clear error styling from all fields"""
        self.username_input.setStyleSheet("""
            QLineEdit#UsernameInput {
                padding: 12px 15px;
                border-radius: 10px;
                border: 2px solid #152238;
                background-color: white;
                color: #152238;
                font-size: 14px;
            }
            QLineEdit#UsernameInput:focus {
                border-color: #2E5A8C;
            }
        """)
        self.password_input.setStyleSheet("""
            QLineEdit#PasswordInput {
                padding: 12px 15px;
                border-radius: 10px;
                border: 2px solid #152238;
                background-color: white;
                color: #152238;
                font-size: 14px;
            }
            QLineEdit#PasswordInput:focus {
                border-color: #2E5A8C;
            }
        """)