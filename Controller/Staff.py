from PyQt6.QtWidgets import QWidget
from Model.user_model import UserModel
from View.staff_login_view import StaffLoginView


class StaffLoginController:
    def __init__(self, back_callback, login_success_callback):
        self.back_callback = back_callback
        self.login_success_callback = login_success_callback
        self.user_model = UserModel()

        # Initialize view
        self.view = StaffLoginView()

        print("\n🔍 DEBUG: StaffLoginView attributes:")
        for attr_name in dir(self.view):
            if not attr_name.startswith('__'):
                print(f"  - {attr_name}: {type(getattr(self.view, attr_name))}")

        # Connect signals - FIRST CHECK IF ATTRIBUTES EXIST
        if hasattr(self.view, 'back_btn'):
            self.view.back_btn.clicked.connect(self.on_back)
        else:
            print("⚠️ Warning: back_btn not found in StaffLoginView")

        if hasattr(self.view, 'login_btn'):
            self.view.login_btn.clicked.connect(self.on_login)
        else:
            print("⚠️ Warning: login_btn not found in StaffLoginView")

    def on_back(self):
        """Handle back button click"""
        # Check if method exists
        if hasattr(self.view, 'clear_form'):
            self.view.clear_form()
        self.back_callback()

    def on_login(self):
        """Handle login button click"""
        # Get credentials from view
        if hasattr(self.view, 'get_login_credentials'):
            credentials = self.view.get_login_credentials()
            username = credentials["username"]
            password = credentials["password"]
        else:
            # Try alternative method names
            if hasattr(self.view, 'get_credentials'):
                credentials = self.view.get_credentials()
                username = credentials["username"]
                password = credentials["password"]
            else:
                # Try direct access to input fields
                if hasattr(self.view, 'username_input'):
                    username = self.view.username_input.text()
                elif hasattr(self.view, 'username_field'):
                    username = self.view.username_field.text()
                else:
                    print("❌ Error: Cannot find username field")
                    return

                if hasattr(self.view, 'password_input'):
                    password = self.view.password_input.text()
                elif hasattr(self.view, 'password_field'):
                    password = self.view.password_field.text()
                else:
                    print("❌ Error: Cannot find password field")
                    return

        # Basic validation
        if not username or not password:
            # Check which error method exists
            if hasattr(self.view, 'show_error'):
                self.view.show_error("Missing Fields", "Please enter both username and password")
            elif hasattr(self.view, 'show_error_message'):
                self.view.show_error_message("Missing Fields", "Please enter both username and password")
            else:
                print("Please enter both username and password")
            return

        # Authenticate using model
        user = self.user_model.authenticate_staff(username, password)

        if user:
            # Check account status
            if user["status_name"] != "active":
                if hasattr(self.view, 'show_inactive_account_error'):
                    self.view.show_inactive_account_error()
                elif hasattr(self.view, 'show_error'):
                    self.view.show_error("Account Inactive", "Your account is inactive. Please contact admin.")
                else:
                    print("Account is inactive")
                return

            # Prepare user data
            user_data = {
                "id": user["id"],
                "username": user["username"],
                "name": user["name"],
                "email": user["email"],
                "role": user["role"],
                "status": user["status_name"]
            }

            # Clear form
            if hasattr(self.view, 'clear_form'):
                self.view.clear_form()

            # Success callback
            self.login_success_callback("staff", user_data)
        else:
            # Show invalid credentials error
            if hasattr(self.view, 'show_invalid_credentials_error'):
                self.view.show_invalid_credentials_error()
            elif hasattr(self.view, 'show_error'):
                self.view.show_error("Invalid Credentials", "Invalid username or password")
            else:
                print("Invalid username or password")

    def get_view(self):
        """Return the view widget for display"""
        return self.view

    def show(self):
        """Show the login form"""
        self.view.show()
        if hasattr(self.view, 'focus_username'):
            self.view.focus_username()