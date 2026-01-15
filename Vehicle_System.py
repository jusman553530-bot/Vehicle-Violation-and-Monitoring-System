# Vehicle_System.py - ONLY ICON PATHS FIXED
from PyQt6.QtWidgets import (
    QApplication, QWidget, QLabel, QPushButton,
    QVBoxLayout, QHBoxLayout, QFrame, QMessageBox
)
from PyQt6.QtGui import QFont, QPixmap
from PyQt6.QtCore import Qt

from Model.database import initialize_database
from Controller.Admin import AdminLoginController
from Controller.Staff import StaffLoginController


class MainWindow(QWidget):
    def __init__(self):
        super().__init__()

        # ADD THIS: Store the current controller
        self.current_controller = None

        print("🚀 Starting Vehicle System...")

        # Initialize database
        print("🗄️  Initializing database...")
        initialize_database()
        print("✅ Database initialized")

        self.setWindowTitle("Vehicle Violation and Monitoring System")
        self.showMaximized()

        # MAIN LAYOUT
        self.main_layout = QVBoxLayout()
        self.main_layout.setContentsMargins(20, 10, 20, 10)
        self.main_layout.setSpacing(5)
        self.main_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # LOGO - ONLY PATH CHANGED
        logo_label = QLabel()
        pix = QPixmap("View/icons/Vehicheckk.png").scaled(150, 150, Qt.AspectRatioMode.KeepAspectRatio)
        logo_label.setPixmap(pix)
        logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(logo_label)

        # TITLE
        self.title = QLabel("Vehicle Violation and Monitoring System")
        self.title.setFont(QFont("Segoe UI", 28, QFont.Weight.Bold))
        self.title.setStyleSheet("color: #152238;")
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(self.title)

        # SUBTITLE
        self.subtitle = QLabel("Select your role to continue")
        self.subtitle.setFont(QFont("Segoe UI", 15))
        self.subtitle.setStyleSheet("color: #152238;")
        self.subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.main_layout.addWidget(self.subtitle)

        # ROLE CARDS CONTAINER
        self.card_container = QFrame()
        self.card_layout = QHBoxLayout(self.card_container)
        self.card_layout.setSpacing(30)
        self.card_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)

        # FIXED ICON PATHS - Changed to "View/icons/"
        self.admin_card = self.create_role_card("View/icons/admin_icon.png", "Admin", "Login as Admin")
        self.staff_card = self.create_role_card("View/icons/stafff.png", "Staff", "Login as Staff")

        self.card_layout.addWidget(self.admin_card)
        self.card_layout.addWidget(self.staff_card)

        self.main_layout.addWidget(self.card_container)
        self.setLayout(self.main_layout)
        self.setStyleSheet("QWidget { background-color: #D6DCE3; }")

        print("✅ Main window ready")

    def create_role_card(self, image_path, title, button_label):
        card = QFrame()
        card.setFixedSize(360, 280)
        card.setStyleSheet("""
            QFrame {
                background-color: #D6DCE3;
                border-radius: 20px;
                border: 2px solid #152238;
            }
        """)

        layout = QVBoxLayout(card)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setContentsMargins(20, 10, 20, 20)  # Added to move icon up: less top margin

        icon = QLabel()
        pix = QPixmap(image_path).scaled(110, 110, Qt.AspectRatioMode.KeepAspectRatio)
        icon.setPixmap(pix)
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon)

        title_label = QLabel(title)
        title_label.setFont(QFont("Segoe UI", 16, QFont.Weight.Bold))
        title_label.setStyleSheet("color: #152238; border: none;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

        button = QPushButton(button_label)
        button.setFixedHeight(45)
        button.setStyleSheet("""
            QPushButton {
                background-color: #152238;
                color: white;
                border-radius: 12px;
                font-size: 14px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #021939;
            }
        """)

        if title == "Admin":
            button.clicked.connect(self.show_admin_login)
        else:
            button.clicked.connect(self.show_staff_login)

        layout.addWidget(button)
        return card

    def show_admin_login(self):
        print("👑 Showing admin login...")
        self.clear_cards()
        self.title.setText("Admin Login")
        self.subtitle.setText("Enter your credentials")

        # Clear previous controller
        if self.current_controller:
            self.current_controller = None

        # Create controller - NO CHANGES HERE
        self.current_controller = AdminLoginController(
            back_callback=self.back_to_menu,
            login_success_callback=lambda role, user_data: self.load_dashboard(role, user_data)
        )

        # Get widget from controller and add it
        admin_widget = self.current_controller.get_widget()
        self.card_layout.addWidget(admin_widget)
        print("✅ Admin login form displayed")

    def show_staff_login(self):
        print("👮 Showing staff login...")
        self.clear_cards()
        self.title.setText("Staff Login")
        self.subtitle.setText("Enter your credentials")

        # Clear previous controller
        if self.current_controller:
            self.current_controller = None

        # CHANGED: Use StaffLoginController instead of StaffLoginForm
        self.current_controller = StaffLoginController(
            back_callback=self.back_to_menu,
            login_success_callback=lambda role, user_data: self.load_dashboard(role, user_data)
        )

        # Get widget from controller and add it
        staff_widget = self.current_controller.get_view()  # CHANGED: Use get_view()
        self.card_layout.addWidget(staff_widget)
        print("✅ Staff login form displayed")

    def load_dashboard(self, role, user_data):
        """Load the appropriate dashboard based on role"""
        print(f"🚀 Loading {role} dashboard for {user_data['name']}...")

        self.clear_cards()
        self.title.setText(f"{role.capitalize()} Dashboard")
        self.subtitle.setText("")

        try:
            if role == "admin":
                # Import and create the dashboard CONTROLLER
                from Controller.AdminDashboard import AdminDashboard

                # Create the controller with user data and logout callback
                dashboard_controller = AdminDashboard(
                    current_user=user_data,
                    logout_callback=self.back_to_menu  # When logout, go back to main menu
                )

                # Get the WIDGET from the controller (it inherits from QWidget)
                dashboard_widget = dashboard_controller

                # Add the widget to layout
                self.card_layout.addWidget(dashboard_widget)

                print(f"✅ Admin dashboard loaded for {user_data['name']}")

            else:
                # CHANGED: Use staff dashboard controller
                from Controller.StaffDashboard import StaffDashboardController

                # Create controller
                dashboard_controller = StaffDashboardController(
                    current_user_name=user_data["username"],
                    login_callback=self.back_to_menu
                )

                # Get the view widget from controller
                dashboard_widget = dashboard_controller.view

                # Add the widget to layout
                self.card_layout.addWidget(dashboard_widget)
                print(f"✅ Staff dashboard loaded for {user_data['name']}")

        except ImportError as e:
            print(f"❌ Import error: {e}")
            QMessageBox.critical(self, "Error",
                                 f"Cannot load dashboard: {e}\n\nMake sure dashboard files exist.")
            self.back_to_menu()
        except Exception as e:
            print(f"❌ Error loading dashboard: {e}")
            import traceback
            traceback.print_exc()
            QMessageBox.critical(self, "Error",
                                 f"Failed to load dashboard: {str(e)}")
            self.back_to_menu()

    def clear_cards(self):
        """Safely remove all widgets from card layout"""
        # Remove all widgets from card layout
        while self.card_layout.count():
            item = self.card_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.hide()
                widget.setParent(None)

        # Clear controller reference
        self.current_controller = None

    def back_to_menu(self):
        """Reset to main menu view"""
        print("🏠 Returning to main menu...")
        self.clear_cards()
        self.title.setText("Vehicle Violation and Monitoring System")
        self.subtitle.setText("Select your role to continue")

        # Recreate fresh cards with fixed paths
        self.admin_card = self.create_role_card("View/icons/admin_icon.png", "Admin", "Login as Admin")
        self.staff_card = self.create_role_card("View/icons/stafff.png", "Staff", "Login as Staff")

        self.card_layout.addWidget(self.admin_card)
        self.card_layout.addWidget(self.staff_card)
        print("✅ Main menu restored")


if __name__ == "__main__":
    import sys

    app = QApplication(sys.argv)
    window = MainWindow()
    window.show()
    sys.exit(app.exec())