# Controller/Admin.py
from PyQt6.QtWidgets import QMessageBox
from Model.user_model import UserModel
from View.admin_login_view import AdminLoginFormView


class AdminLoginController:  # ← ONLY CHANGED THE CLASS NAME
    def __init__(self, back_callback, login_success_callback):
        print("🔥 ADMIN CONTROLLER STARTING")

        self.back_callback = back_callback
        self.login_success_callback = login_success_callback

        # Create View
        self.view = AdminLoginFormView()
        print("✅ View created")

        # Create Model
        self.user_model = UserModel()
        print("✅ Model created")

        # DIRECT BUTTON CONNECTIONS - NO SIGNALS
        self.view.back_btn.clicked.connect(self.handle_back)
        self.view.login_btn.clicked.connect(self.handle_login)
        print("✅ Buttons connected directly")

    def get_widget(self):
        return self.view

    def handle_back(self):
        print("← Back clicked")
        self.back_callback()

    def handle_login(self):
        print("🟢 LOGIN BUTTON CLICKED!")

        # Get data
        data = self.view.get_login_data()
        username = data["username"]
        password = data["password"]

        print(f"🔑 Username: '{username}', Password: '{password}'")

        # Basic validation
        if not username or not password:
            self.show_error("Error", "Please enter username and password")
            return

        try:
            # Get user from Model
            user = self.user_model.get_current_user(username)
            print(f"📊 Database returned: {user}")

            if not user:
                self.show_error("Error", "User not found")
                return

            # Check password
            if user.get("password") != password:
                self.show_error("Error", "Wrong password")
                return

            # Check role
            if user.get("role") != "admin":
                self.show_error("Error", "Not an admin account")
                return

            # Success!
            print("🎉 LOGIN SUCCESS!")
            self.view.clear_form()

            # Prepare user data
            user_data = {
                "id": user["id"],
                "username": user["username"],
                "name": user["name"],
                "email": user.get("email", ""),
                "role": user["role"],
                "status": user.get("status_name", "active")
            }

            # Call the success callback
            print("📞 Calling success callback...")
            self.login_success_callback("admin", user_data)

        except Exception as e:
            print(f"💥 ERROR: {e}")
            import traceback
            traceback.print_exc()
            self.show_error("Error", str(e))

    def show_error(self, title, message):
        msg = QMessageBox()
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.setWindowTitle(title)
        msg.setText(message)
        msg.exec()
        print(f"⚠️ Error shown: {title} - {message}")

    def show_success(self, title, message):
        """Show success message using View"""
        msg = self.view.show_message(title, message, QMessageBox.Icon.Information)
        msg.exec()

    def reset_form(self):
        """Reset the login form"""
        self.view.clear_form()
        self.view.clear_error_style()
        self.view.set_loading_state(False)
        self.view.set_username_focus()

    def set_username(self, username: str):
        """Prefill username field"""
        self.view.username_input.setText(username)
        self.view.set_password_focus()