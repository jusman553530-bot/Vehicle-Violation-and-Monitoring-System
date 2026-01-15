# Controller/AdminDashboard.py - COMPLETE VERSION
from PyQt6.QtWidgets import QWidget, QMessageBox, QVBoxLayout, QDialog, QMessageBox, QPushButton, QHBoxLayout, \
    QProgressDialog
from PyQt6.QtCore import QTimer, QDate, QCoreApplication, Qt
from Model.database import get_connection
from Model.violation_model import ViolationModel
from Model.user_model import UserModel
from View.admin_dashboard_view import AdminDashboardView
import re
# Add to your controller imports
from PyQt6.QtWidgets import QFileDialog
from PyQt6.QtCore import QDate
# At the top of AdminDashboard.py
from Controller.export_worker import ExportWorker
import os


class AdminDashboard(QWidget):
    def __init__(self, current_user, logout_callback=None):
        super().__init__()
        # In your AdminDashboardController __init__ method, add:

        # ========== CONNECT EXPORT BUTTON ==========
        QTimer.singleShot(100, self.setup_chart_export)

        self.current_user = current_user
        self.logout_callback = logout_callback

        # ========== INITIALIZE MODELS ==========
        self.violation_model = ViolationModel()
        self.user_model = UserModel()

        # Load data
        self.violations = self.violation_model.load_all()
        self.users = self.user_model.load_all()

        # Load activity logs
        self.activity_logs = []
        self.load_activity_logs_from_db()

        # ========== INITIALIZE VIEW ==========
        self.view = AdminDashboardView()

        # Set up the main layout for THIS widget (AdminDashboard)
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.addWidget(self.view)

        # ========== BUILD INITIAL PAGE ==========
        # Build and show overview page immediately
        self.view.page_overview = self.view.build_overview_page(self.violations, self.users)
        self.view.switch_tab(self.view.btn_overview, "overview", self.view.page_overview)

        # ========== CONNECT SIGNALS ==========
        self.setup_connections()

        # Set window properties
        self.setWindowTitle("Admin Dashboard")

    def setup_connections(self):
        """Connect UI events to controller methods"""
        print("🔗 Setting up dashboard connections...")

        # Tab navigation
        self.view.btn_overview.clicked.connect(lambda: self.switch_tab("overview"))
        self.view.btn_register.clicked.connect(lambda: self.switch_tab("register"))
        self.view.btn_view.clicked.connect(lambda: self.switch_tab("view"))
        self.view.btn_users.clicked.connect(lambda: self.switch_tab("users"))
        self.view.btn_logs.clicked.connect(lambda: self.switch_tab("logs"))
        self.view.btn_account.clicked.connect(lambda: self.switch_tab("account"))

    # In Controller/AdminDashboard.py - Add this line to connect the button
    def switch_tab(self, page_name):
        """Handle tab switching"""
        print(f"🔄 Switching to {page_name} tab...")

        button_map = {
            "overview": self.view.btn_overview,
            "register": self.view.btn_register,
            "view": self.view.btn_view,
            "users": self.view.btn_users,
            "logs": self.view.btn_logs,
            "account": self.view.btn_account
        }

        button = button_map.get(page_name)
        if not button:
            print(f"❌ No button found for page: {page_name}")
            return

        # Build page if needed
        if page_name == "overview":
            if not self.view.page_overview:
                print("📊 Building overview page...")
                self.view.page_overview = self.view.build_overview_page(self.violations, self.users)
            self.view.switch_tab(button, page_name, self.view.page_overview)

        elif page_name == "register":
            if not self.view.page_register:
                print("📝 Building register page...")
                self.view.page_register = self.view.build_register_page()
                # Connect submit button AFTER building the page
                self.view.submit_violation_btn.clicked.connect(self.save_violation)
            self.view.switch_tab(button, page_name, self.view.page_register)

        elif page_name == "view":
            if not self.view.page_view:
                print("👁️ Building view page...")
                self.view.page_view = self.view.build_view_page()
            self.view.switch_tab(button, page_name, self.view.page_view)
            # Load violations after a short delay
            QTimer.singleShot(100, lambda: self.load_violations_list(self.violations))

        elif page_name == "users":
            if not self.view.page_users:
                print("👥 Building users page...")
                self.view.page_users = self.view.build_user_management_page()
                # CONNECT THE ADD USER BUTTON HERE
                self.view.add_user_btn.clicked.connect(self.add_new_user)
            self.view.switch_tab(button, page_name, self.view.page_users)
            # Load users after a short delay
            QTimer.singleShot(100, lambda: self.load_users_list(self.users))

        elif page_name == "logs":
            if not self.view.page_logs:
                print("📋 Building logs page...")
                self.view.page_logs = self.view.build_staff_logs_page()
            self.view.switch_tab(button, page_name, self.view.page_logs)
            # Load logs after a short delay
            QTimer.singleShot(100, lambda: self.load_logs_list(self.activity_logs))

        elif page_name == "account":
            if not self.view.page_account:
                print("👤 Building account page...")
                self.view.page_account = self.view.build_account_page(self.current_user)
                self.setup_account_page_buttons()
            self.view.switch_tab(button, page_name, self.view.page_account)

        print(f"✅ Switched to {page_name} tab")

    # ========== EXPORT METHODS ==========

    def setup_chart_export(self):
        """Setup chart export button connection"""
        if hasattr(self.view, 'export_chart_btn'):
            self.view.export_chart_btn.clicked.connect(self.export_violations_data)

    def export_violations_data(self):
        """Handle export button click"""
        print("📤 Exporting violations data...")

        # Show export dialog
        export_dialog = self.view.create_export_dialog(self.violations)

        if export_dialog.exec() == QDialog.DialogCode.Accepted:
            export_params = export_dialog.export_params

            # Ask for save location
            file_dialog = QFileDialog()
            file_dialog.setWindowTitle("Save Export File")

            if export_params['format'] == 'PDF Document':
                file_dialog.setDefaultSuffix(".pdf")
                file_dialog.setNameFilter("PDF Files (*.pdf)")
                default_name = f"violations_report_{export_params['period']}_{QDate.currentDate().toString('yyyyMMdd')}.pdf"
            else:
                file_dialog.setDefaultSuffix(".csv")
                file_dialog.setNameFilter("CSV Files (*.csv)")
                default_name = f"violations_data_{export_params['period']}_{QDate.currentDate().toString('yyyyMMdd')}.csv"

            file_dialog.selectFile(default_name)
            file_dialog.setAcceptMode(QFileDialog.AcceptMode.AcceptSave)

            if file_dialog.exec():
                file_path = file_dialog.selectedFiles()[0]

                # Filter data based on time period
                filtered_data = self.filter_violations_by_period(
                    export_params['violations_data'],
                    export_params['start_date'],
                    export_params['end_date']
                )

                # Check if we have data to export
                if not filtered_data:
                    QMessageBox.warning(self, "No Data", "No violations found for the selected period.")
                    return

                print(f"📊 Exporting {len(filtered_data)} violations to {file_path}")

                # Show progress dialog and start export
                self.show_export_progress(filtered_data, file_path, export_params)

    def show_export_progress(self, filtered_data, file_path, export_params):
        """Show progress dialog and start export"""
        # IMPORTANT: Create progress dialog BEFORE starting the thread
        self.progress_dialog = QProgressDialog("Preparing export...", "Cancel", 0, 0, self)
        self.progress_dialog.setWindowTitle("Exporting...")
        self.progress_dialog.setWindowModality(Qt.WindowModality.WindowModal)
        self.progress_dialog.setMinimumDuration(0)  # Show immediately

        # Show the dialog immediately
        self.progress_dialog.show()
        QCoreApplication.processEvents()

        # Start export in background thread
        self.start_export_thread(filtered_data, file_path, export_params)

    def start_export_thread(self, filtered_data, file_path, export_params):
        """Start the export worker thread"""
        # Determine export type
        export_type = 'pdf' if export_params['format'] == 'PDF Document' else 'csv'

        # Create and configure worker
        self.export_worker = ExportWorker(
            export_type=export_type,
            data=filtered_data,
            file_path=file_path,
            params=export_params
        )

        # Connect signals
        self.export_worker.progress.connect(self.on_export_progress)
        self.export_worker.finished.connect(self.on_export_finished)

        # Start the thread
        self.export_worker.start()

        # DEBUG: Print thread status
        print(f"🎬 Export worker started: {self.export_worker.isRunning()}")

    def on_export_progress(self, message):
        """Update progress message"""
        print(f"📢 Progress: {message}")
        if hasattr(self, 'progress_dialog') and self.progress_dialog:
            self.progress_dialog.setLabelText(message)
            # Force UI update
            QCoreApplication.processEvents()

    def on_export_finished(self, success, message):
        """Handle export completion"""
        print(f"✅ Export finished: success={success}, message={message}")

        # Force UI update before closing dialog
        QCoreApplication.processEvents()

        # Close progress dialog
        if hasattr(self, 'progress_dialog') and self.progress_dialog:
            self.progress_dialog.close()
            self.progress_dialog = None

        # Clean up worker
        if hasattr(self, 'export_worker'):
            self.export_worker.quit()
            self.export_worker.wait()
            self.export_worker = None

        # Show result with a slight delay to ensure UI is updated
        QTimer.singleShot(100, lambda: self.show_export_result(success, message))

    def show_export_result(self, success, message):
        """Show export result message"""
        if success:
            QMessageBox.information(self, "Success", message)
        else:
            QMessageBox.warning(self, "Export Failed", message)

    def filter_violations_by_period(self, violations, start_date, end_date):
        """Filter violations by date range"""
        if not start_date and not end_date:
            return violations

        filtered = []
        for violation in violations:
            violation_date = violation.get('violation_date')
            if not violation_date:
                continue

            # Parse date string (assuming format: YYYY-MM-DD)
            try:
                if start_date and end_date:
                    if start_date <= violation_date <= end_date:
                        filtered.append(violation)
                elif start_date:
                    if violation_date >= start_date:
                        filtered.append(violation)
                elif end_date:
                    if violation_date <= end_date:
                        filtered.append(violation)
            except:
                continue

        return filtered

    # ========== ACCOUNT PAGE METHODS ==========

    def setup_account_page_buttons(self):
        """Setup buttons for account page"""
        from PyQt6.QtWidgets import QPushButton

        # Clear any existing buttons
        while self.view.account_buttons_layout.count():
            item = self.view.account_buttons_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)

        # Save Changes Button
        save_btn = QPushButton("Save Changes")
        save_btn.setFixedSize(180, 45)
        save_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #152238;
                color: white;
                border-radius: 8px;
                font-size: 15px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #0f1a30;
            }}
        """)
        save_btn.clicked.connect(self.save_account_changes)

        # Logout Button
        logout_btn = QPushButton("Logout")
        logout_btn.setFixedSize(180, 45)
        logout_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #dc2626;
                color: white;
                border-radius: 8px;
                font-size: 15px;
                font-weight: bold;
            }}
            QPushButton:hover {{
                background-color: #b91c1c;
            }}
        """)

        # Connect logout to confirmation dialog
        logout_btn.clicked.connect(self.confirm_logout)

        self.view.account_buttons_layout.addStretch()
        self.view.account_buttons_layout.addWidget(save_btn)
        self.view.account_buttons_layout.addWidget(logout_btn)

    def confirm_logout(self):
        """Show logout confirmation dialog"""
        from PyQt6.QtWidgets import QMessageBox

        # Create custom logout confirmation dialog
        logout_dialog = QMessageBox()
        logout_dialog.setIcon(QMessageBox.Icon.Question)
        logout_dialog.setWindowTitle("Confirm Logout")
        logout_dialog.setText("Are you sure you want to logout?")

        # Apply your custom styling
        logout_dialog.setStyleSheet(f"""
            QMessageBox {{
                background-color: #D6DCE3;
                color: #152238;
                font-size: 14px;
            }}
            QMessageBox QLabel {{
                color: #152238;
                font-size: 14px;
                font-weight: 500;
            }}
        """)

        # Create custom buttons (not using standard buttons to get full control)
        logout_dialog.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        # Get the buttons
        yes_btn = logout_dialog.button(QMessageBox.StandardButton.Yes)
        no_btn = logout_dialog.button(QMessageBox.StandardButton.No)

        # Style YES button: Red background, white font
        yes_btn.setText("Logout")
        yes_btn.setStyleSheet("""
            QPushButton {
                background-color: #dc2626;
                color: white;
                border: 2px solid #dc2626;
                border-radius: 6px;
                padding: 8px 20px;
                font-size: 14px;
                font-weight: bold;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #b91c1c;
                border: 2px solid #b91c1c;
            }
            QPushButton:pressed {
                background-color: #991b1b;
                border: 2px solid #991b1b;
            }
        """)

        # Style NO button: Transparent background, #152238 border
        no_btn.setText("No")
        no_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: #152238;
                border: 2px solid #152238;
                border-radius: 6px;
                padding: 8px 20px;
                font-size: 14px;
                font-weight: bold;
                min-width: 100px;
            }}
            QPushButton:hover {{
                background-color: rgba(21, 34, 56, 0.1);
                border: 2px solid #152238;
            }}
            QPushButton:pressed {{
                background-color: rgba(21, 34, 56, 0.2);
                border: 2px solid #152238;
            }}
        """)

        # Set default button (No)
        logout_dialog.setDefaultButton(no_btn)

        # Show dialog and check response
        reply = logout_dialog.exec()

        if reply == QMessageBox.StandardButton.Yes:
            print("👋 Logging out...")
            if self.logout_callback:
                self.logout_callback()
        else:
            print("↩️ Logout cancelled")

    # ========== DATA LOADING METHODS ==========

    def load_activity_logs_from_db(self):
        """Load activity logs from database"""
        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("""
                           SELECT al.id, u.name as user_name, al.action, al.details, al.timestamp
                           FROM activity_logs al
                                    LEFT JOIN users u ON al.user_id = u.id
                           ORDER BY al.timestamp DESC LIMIT 100
                           """)

            db_logs = cursor.fetchall()
            self.activity_logs = []

            for log in db_logs:
                self.activity_logs.append({
                    "id": log["id"],
                    "user_name": log["user_name"] or "System",
                    "action": log["action"],
                    "details": log["details"] or "",
                    "timestamp": log["timestamp"].strftime("%Y-%m-d %H:%M:%S")
                })

            conn.close()
            print(f"✅ Loaded {len(self.activity_logs)} activity logs")
        except Exception as e:
            print(f"❌ Error loading activity logs: {e}")

    def load_violations_list(self, violations):
        """Load violations list in view"""
        if hasattr(self.view, 'load_violations_list'):
            print(f"📋 Loading {len(violations)} violations into view...")
            self.view.load_violations_list(violations)
            # Setup action buttons after loading
            QTimer.singleShot(150, self.setup_violation_actions)

    def load_users_list(self, users):
        """Load users list in view"""
        if hasattr(self.view, 'load_users_list'):
            print(f"👥 Loading {len(users)} users into view...")
            self.view.load_users_list(users)
            # Setup user action buttons after loading
            QTimer.singleShot(150, self.setup_user_actions)

    def load_logs_list(self, logs):
        """Load logs list in view"""
        if hasattr(self.view, 'load_logs_list'):
            print(f"📊 Loading {len(logs)} logs into view...")
            self.view.load_logs_list(logs)

    # ========== ACTION SETUP METHODS ==========

    def setup_violation_actions(self):
        """Setup action buttons for all violations in the list"""
        if not hasattr(self.view, 'violation_items'):
            return

        for violation_widget in self.view.violation_items:
            violation_data = violation_widget.violation_data

            # Connect edit button
            if hasattr(violation_widget, 'edit_btn'):
                try:
                    violation_widget.edit_btn.clicked.disconnect()
                except:
                    pass
                violation_widget.edit_btn.clicked.connect(
                    lambda checked, v=violation_data: self.edit_violation(v)
                )

            # Connect resolve button
            if hasattr(violation_widget, 'resolve_btn'):
                try:
                    violation_widget.resolve_btn.clicked.disconnect()
                except:
                    pass
                # FIX: Connect to on_resolve_violation instead of resolve_violation
                violation_widget.resolve_btn.clicked.connect(
                    lambda checked, v=violation_data: self.on_resolve_violation(v)
                )

            # Connect print button
            if hasattr(violation_widget, 'print_btn'):
                try:
                    violation_widget.print_btn.clicked.disconnect()
                except:
                    pass
                violation_widget.print_btn.clicked.connect(
                    lambda checked, v=violation_data: self.print_violation(v)
                )

            # Connect delete button
            if hasattr(violation_widget, 'delete_btn'):
                try:
                    violation_widget.delete_btn.clicked.disconnect()
                except:
                    pass
                violation_widget.delete_btn.clicked.connect(
                    lambda checked, v=violation_data: self.delete_violation(v)
                )

    def setup_user_actions(self):
        """Setup action buttons for all users in the list"""
        if not hasattr(self.view, 'user_items'):
            return

        for user_widget in self.view.user_items:
            user_data = user_widget.user_data

            # Connect edit button
            if hasattr(user_widget, 'edit_btn'):
                user_widget.edit_btn.clicked.connect(
                    lambda checked, u=user_data: self.edit_user(u)
                )

            # Connect toggle status button
            if hasattr(user_widget, 'toggle_btn'):
                user_widget.toggle_btn.clicked.connect(
                    lambda checked, u=user_data: self.toggle_user_status(u)
                )

            # Connect delete button (check if not current user)
            if hasattr(user_widget, 'delete_btn'):
                if user_data.get("username") != self.current_user.get("username"):
                    user_widget.delete_btn.clicked.connect(
                        lambda checked, u=user_data: self.delete_user(u)
                    )
                else:
                    # Disable delete button for current user
                    user_widget.delete_btn.setEnabled(False)
                    user_widget.delete_btn.setToolTip("Cannot delete your own account")
                    user_widget.delete_btn.setStyleSheet("""
                        QPushButton {
                            background-color: #E5E7EB;
                            color: #9CA3AF;
                            border: 1px solid #D1D5DB;
                            border-radius: 3px;
                            padding: 4px;
                        }
                    """)

    # ========== VIOLATION METHODS ==========

    def save_violation(self):
        """Save new violation"""
        if not hasattr(self.view, 'get_register_form_data'):
            return

        form_data = self.view.get_register_form_data()
        if not form_data:
            return

        # Validate Vehicle Number format
        vehicle_pattern = re.compile(r'^[A-Z]{3}-\d{3}$')

        if not vehicle_pattern.match(form_data["vehicle"]):
            QMessageBox.warning(self, "Invalid Format",
                                "Vehicle Number must be in format 'ABC-123' (3 uppercase letters, hyphen, 3 digits)")
            return

        # Validate other required fields
        missing_fields = []
        if not form_data["violation"]:
            missing_fields.append("Violation Type")
        if not form_data["location"]:
            missing_fields.append("Location")
        if not form_data["fine"]:
            missing_fields.append("Fine Amount")

        if missing_fields:
            QMessageBox.warning(self, "Missing Information",
                                "Please fill in the following fields:\n" + "\n".join(
                                    [f"• {field}" for field in missing_fields]))
            return

        # Convert fine to float
        try:
            fine_int = int(form_data["fine"])
            fine_float = float(fine_int)
        except ValueError:
            QMessageBox.warning(self, "Invalid Fine Amount", "Fine Amount must be a valid whole number")
            return

        # Use violation model to save
        violation_data = {
            "vehicle_number": form_data["vehicle"],
            "violation_name": form_data["violation"],
            "location": form_data["location"],
            "violation_date": form_data["date"],
            "violation_time": form_data["time"],
            "fine_amount": fine_float,
            "registered_by_user_id": self.current_user.get("id")
        }

        success, message = self.violation_model.save(violation_data)

        if success:
            # Refresh local data
            self.violations = self.violation_model.load_all()
            self.load_activity_logs_from_db()

            # Clear form
            if hasattr(self.view, 'clear_register_form'):
                self.view.clear_register_form()

            # Show success message
            QMessageBox.information(self, "Success", message)

            # Switch to view page
            self.switch_tab("view")
        else:
            QMessageBox.critical(self, "Error", message)

    def edit_violation(self, violation_data):
        """Handle edit violation button click"""
        print(f"✏️ Editing violation: {violation_data['vehicle_number']}")

        # Create edit dialog using view
        edit_dialog = self.view.create_edit_violation_dialog(violation_data)

        # Add Save and Cancel buttons
        from PyQt6.QtWidgets import QPushButton, QDialogButtonBox

        save_btn = QPushButton("Save Changes")
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #152238;
                color: white;
                border-radius: 6px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0f1a30;
            }
        """)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #6B7280;
                color: white;
                border-radius: 6px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #4B5563;
            }
        """)

        # Connect buttons
        save_btn.clicked.connect(lambda: self.save_violation_changes(edit_dialog, violation_data))
        cancel_btn.clicked.connect(edit_dialog.reject)

        # Add buttons to dialog
        edit_dialog.button_layout.addStretch()
        edit_dialog.button_layout.addWidget(cancel_btn)
        edit_dialog.button_layout.addWidget(save_btn)

        # Show dialog
        if edit_dialog.exec() == QDialog.DialogCode.Accepted:
            print("✅ Violation edited successfully")
            # Refresh the list
            self.violations = self.violation_model.load_all()
            self.load_violations_list(self.violations)

    def save_violation_changes(self, dialog, old_data):
        """Save changes from edit dialog"""
        try:
            # Get data from dialog inputs
            inputs = dialog.inputs

            updated_data = {
                "vehicle_number": inputs["vehicle"].text().strip(),
                "violation_name": inputs["violation"].currentText(),
                "location": inputs["location"].text().strip(),
                "violation_date": inputs["date"].text().strip(),
                "violation_time": inputs["time"].text().strip(),
                "fine_amount": float(inputs["fine"].text().strip()),
                "status": "resolved" if inputs["status"].currentText() == "Resolved" else "pending"
            }

            # Update in database
            success, message = self.violation_model.update(old_data["id"], updated_data)

            if success:
                dialog.accept()
                QMessageBox.information(self, "Success", message)
            else:
                QMessageBox.critical(self, "Error", message)

        except Exception as e:
            QMessageBox.critical(self, "Error", f"Failed to update violation: {str(e)}")

    def delete_violation(self, violation_data):
        """Handle delete violation button click"""
        from PyQt6.QtWidgets import QMessageBox

        reply = QMessageBox.question(
            self,
            "Confirm Delete",
            f"Are you sure you want to delete violation for vehicle {violation_data['vehicle_number']}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No
        )

        if reply == QMessageBox.StandardButton.Yes:
            # Delete from database
            success, message = self.violation_model.delete(violation_data["id"])

            if success:
                # Refresh data
                self.violations = self.violation_model.load_all()
                self.load_violations_list(self.violations)
                self.load_activity_logs_from_db()
                QMessageBox.information(self, "Success", message)
            else:
                QMessageBox.critical(self, "Error", message)

    # ========== ACCOUNT METHODS ==========

    def save_account_changes(self):
        """Save account changes"""
        if not hasattr(self.view, 'get_account_form_data'):
            return

        form_data = self.view.get_account_form_data()
        new_name = form_data["name"]
        new_pass = form_data["new_password"]
        confirm_pass = form_data["confirm_password"]

        if not new_name:
            QMessageBox.warning(self, "Invalid Input", "Name cannot be empty")
            return

        if new_pass and new_pass != confirm_pass:
            QMessageBox.warning(self, "Password Mismatch", "New passwords do not match")
            return

        if new_pass and len(new_pass) < 6:
            QMessageBox.warning(self, "Weak Password", "Password must be at least 6 characters")
            return

        # Use user model to update account
        success, message = self.user_model.update_account(
            self.current_user["username"],
            new_name,
            new_pass if new_pass else None
        )

        if success:
            self.current_user["name"] = new_name
            QMessageBox.information(self, "Success", message)

            # Clear password fields
            if hasattr(self.view, 'clear_account_password_fields'):
                self.view.clear_account_password_fields()
        else:
            QMessageBox.critical(self, "Error", message)

    # ========== USER MANAGEMENT METHODS ==========

    def add_new_user(self):
        """Handle Add New Staff button click - Use original simpler version"""
        from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QFormLayout, QLineEdit, QComboBox, QPushButton, \
            QMessageBox
        from PyQt6.QtCore import Qt
        from Model.database import get_connection

        print("👤 Adding new staff...")

        dlg = QDialog(self)
        dlg.setWindowTitle("Add New Staff Account")
        dlg.setFixedSize(400, 450)

        layout = QVBoxLayout(dlg)

        # Title
        title = QLabel("Create New Staff Account")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #152238; margin-bottom: 10px;")
        layout.addWidget(title)

        # Form
        form = QFormLayout()
        form.setSpacing(15)

        # Full Name
        name_input = QLineEdit()
        name_input.setPlaceholderText("Enter full name")
        name_label = QLabel("Full Name:")
        name_label.setStyleSheet("color: #152238; font-weight: bold;")

        # Username
        username_input = QLineEdit()
        username_input.setPlaceholderText("Enter username")
        username_label = QLabel("Username:")
        username_label.setStyleSheet("color: #152238; font-weight: bold;")

        # Email
        email_input = QLineEdit()
        email_input.setPlaceholderText("Enter email address")
        email_label = QLabel("Email:")
        email_label.setStyleSheet("color: #152238; font-weight: bold;")

        # Password
        password_input = QLineEdit()
        password_input.setPlaceholderText("Enter password")
        password_input.setEchoMode(QLineEdit.EchoMode.Password)
        password_label = QLabel("Password:")
        password_label.setStyleSheet("color: #152238; font-weight: bold;")

        # Confirm Password
        confirm_password_input = QLineEdit()
        confirm_password_input.setPlaceholderText("Confirm password")
        confirm_password_input.setEchoMode(QLineEdit.EchoMode.Password)
        confirm_password_label = QLabel("Confirm Password:")
        confirm_password_label.setStyleSheet("color: #152238; font-weight: bold;")

        # Role
        role_combo = QComboBox()
        role_combo.addItems(["staff", "admin"])  # Added admin option
        role_label = QLabel("Role:")
        role_label.setStyleSheet("color: #152238; font-weight: bold;")

        # Style all inputs
        input_style = """
            QLineEdit {
                background: #FFFFFF;
                color: #152238;
                border: 1px solid #cccccc;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
            }
        """

        for widget in [name_input, username_input, email_input, password_input, confirm_password_input]:
            widget.setStyleSheet(input_style)

        role_combo.setStyleSheet("""
            QComboBox {
                background: #FFFFFF;
                color: #152238;
                border: 1px solid #cccccc;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
            }
        """)

        form.addRow(name_label, name_input)
        form.addRow(username_label, username_input)
        form.addRow(email_label, email_input)
        form.addRow(password_label, password_input)
        form.addRow(confirm_password_label, confirm_password_input)
        form.addRow(role_label, role_combo)

        layout.addLayout(form)
        layout.addSpacing(20)

        # Buttons
        button_layout = QHBoxLayout()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #FFFFFF;
                color: #152238;
                border: 1px solid #152238;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(21, 34, 56, 0.1);
            }
        """)
        cancel_btn.clicked.connect(dlg.reject)

        create_btn = QPushButton("Create Account")
        create_btn.setStyleSheet("""
            QPushButton {
                background-color: #152238;
                color: #FFFFFF;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0f1a30;
            }
        """)

        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(create_btn)
        layout.addLayout(button_layout)

        def create_account():
            name = name_input.text().strip()
            username = username_input.text().strip()
            email = email_input.text().strip()
            password = password_input.text().strip()
            confirm_password = confirm_password_input.text().strip()
            role = role_combo.currentText()

            # Validation - include email
            if not all([name, username, email, password, confirm_password]):
                QMessageBox.warning(dlg, "Missing Fields", "Please fill in all fields")
                return

            # Simple email validation
            if "@" not in email or "." not in email:
                QMessageBox.warning(dlg, "Invalid Email", "Please enter a valid email address")
                return

            if password != confirm_password:
                QMessageBox.warning(dlg, "Password Mismatch", "Passwords do not match")
                return

            if len(password) < 6:
                QMessageBox.warning(dlg, "Weak Password", "Password must be at least 6 characters")
                return

            try:
                conn = get_connection()
                cursor = conn.cursor()

                # Check if username already exists
                cursor.execute("SELECT username FROM users WHERE username = %s", (username,))
                if cursor.fetchone():
                    QMessageBox.warning(dlg, "Username Taken", "Username already exists")
                    conn.close()
                    return

                # Check if email already exists
                cursor.execute("SELECT email FROM users WHERE email = %s", (email,))
                if cursor.fetchone():
                    QMessageBox.warning(dlg, "Email Taken", "Email already registered")
                    conn.close()
                    return

                # Get active status ID
                cursor.execute("SELECT id FROM status WHERE status_name = 'active'")
                status_result = cursor.fetchone()
                if not status_result:
                    QMessageBox.warning(dlg, "Error", "Active status not found")
                    conn.close()
                    return
                status_id = status_result[0]

                # Insert new user with email
                cursor.execute("""
                               INSERT INTO users (name, username, email, password, role, status_id)
                               VALUES (%s, %s, %s, %s, %s, %s)
                               """, (name, username, email, password, role, status_id))

                # Get admin user ID for logging
                cursor.execute("SELECT id FROM users WHERE username = %s", (self.current_user["username"],))
                admin_result = cursor.fetchone()
                admin_id = admin_result[0] if admin_result else None

                # LOG THE ACTIVITY
                if admin_id:
                    cursor.execute("""
                                   INSERT INTO activity_logs (user_id, user_name, action, details)
                                   VALUES (%s, %s, %s, %s)
                                   """, (
                        admin_id,
                        self.current_user["name"],
                        "Created User",
                        f"Created new user: {name} ({email})"
                    ))

                conn.commit()
                conn.close()

                # Refresh the users list
                self.users = self.user_model.load_all()
                self.load_users_list(self.users)
                self.load_activity_logs_from_db()

                QMessageBox.information(dlg, "Success", "Account created successfully!")
                dlg.accept()

            except Exception as e:
                QMessageBox.critical(dlg, "Database Error", f"Error: {e}")

        create_btn.clicked.connect(create_account)
        dlg.exec()

    def edit_user(self, user_data):
        """Handle edit user button click - Use original approach"""
        from PyQt6.QtWidgets import QDialog, QVBoxLayout, QLabel, QFormLayout, QLineEdit, QComboBox, QPushButton, \
            QMessageBox, QHBoxLayout
        from Model.database import get_connection

        print(f"✏️ Editing user: {user_data['name']}")

        dlg = QDialog(self)
        dlg.setWindowTitle("Edit User")
        dlg.setFixedSize(400, 300)

        layout = QVBoxLayout(dlg)

        # Title
        title = QLabel(f"Edit User: {user_data['name']}")
        title.setStyleSheet("font-size: 16px; font-weight: bold; color: #152238; margin-bottom: 10px;")
        layout.addWidget(title)

        form = QFormLayout()
        form.setSpacing(15)

        # Name
        name_input = QLineEdit(user_data["name"])
        name_label = QLabel("Name:")
        name_label.setStyleSheet("color: #152238; font-weight: bold;")

        # Email
        email_input = QLineEdit(user_data["email"])
        email_label = QLabel("Email:")
        email_label.setStyleSheet("color: #152238; font-weight: bold;")

        # Role
        role_input = QComboBox()
        role_input.addItems(["staff", "admin"])
        role_input.setCurrentText(user_data["role"].lower())
        role_label = QLabel("Role:")
        role_label.setStyleSheet("color: #152238; font-weight: bold;")

        # Style inputs
        input_style = """
            QLineEdit {
                background: #FFFFFF;
                color: #152238;
                border: 1px solid #cccccc;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
            }
        """

        for widget in [name_input, email_input]:
            widget.setStyleSheet(input_style)

        role_input.setStyleSheet("""
            QComboBox {
                background: #FFFFFF;
                color: #152238;
                border: 1px solid #cccccc;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
            }
        """)

        form.addRow(name_label, name_input)
        form.addRow(email_label, email_input)
        form.addRow(role_label, role_input)

        layout.addLayout(form)
        layout.addSpacing(20)

        # Buttons
        button_layout = QHBoxLayout()

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setStyleSheet("""
            QPushButton {
                background-color: #FFFFFF;
                color: #152238;
                border: 1px solid #152238;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: rgba(21, 34, 56, 0.1);
            }
        """)
        cancel_btn.clicked.connect(dlg.reject)

        save_btn = QPushButton("Save Changes")
        save_btn.setStyleSheet("""
            QPushButton {
                background-color: #152238;
                color: #FFFFFF;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #0f1a30;
            }
        """)

        def save_changes():
            new_name = name_input.text().strip()
            new_email = email_input.text().strip()
            new_role = role_input.currentText()

            # Validate email
            if "@" not in new_email or "." not in new_email:
                QMessageBox.warning(dlg, "Invalid Email", "Please enter a valid email address")
                return

            try:
                conn = get_connection()
                cursor = conn.cursor()

                # Update user with email
                cursor.execute("""
                               UPDATE users
                               SET name  = %s,
                                   email = %s,
                                   role  = %s
                               WHERE id = %s
                               """, (new_name, new_email, new_role, user_data["id"]))

                # Get admin user ID for logging
                cursor.execute("SELECT id FROM users WHERE username = %s", (self.current_user["username"],))
                admin_result = cursor.fetchone()
                admin_id = admin_result[0] if admin_result else None

                # LOG THE ACTIVITY
                if admin_id:
                    cursor.execute("""
                                   INSERT INTO activity_logs (user_id, user_name, action, details)
                                   VALUES (%s, %s, %s, %s)
                                   """, (
                        admin_id,
                        self.current_user["name"],
                        "Updated User",
                        f"Updated user: {new_name} ({new_email})"
                    ))

                conn.commit()
                conn.close()

                # Update local data
                user_data["name"] = new_name
                user_data["email"] = new_email
                user_data["role"] = new_role.capitalize()

                # Refresh the list
                self.users = self.user_model.load_all()
                self.load_users_list(self.users)
                self.load_activity_logs_from_db()

                QMessageBox.information(dlg, "Success", "User updated successfully!")
                dlg.accept()

            except Exception as e:
                QMessageBox.critical(dlg, "Database Error", f"Error: {e}")

        save_btn.clicked.connect(save_changes)

        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(save_btn)
        layout.addLayout(button_layout)

        dlg.exec()

    def toggle_user_status(self, user_data):
        """Toggle user status between active and inactive"""
        from PyQt6.QtWidgets import QMessageBox
        from Model.database import get_connection

        # Check if user is trying to deactivate themselves
        if user_data["username"] == self.current_user["username"] and user_data["status_name"] == "active":
            QMessageBox.warning(self, "Cannot Deactivate", "You cannot deactivate your own account!")
            return

        # Create confirmation message
        action = "deactivate" if user_data["status_name"] == "active" else "activate"

        confirm = QMessageBox(self)
        confirm.setIcon(QMessageBox.Icon.Question)
        confirm.setWindowTitle(f"Confirm {action.capitalize()}")
        confirm.setText(f"Are you sure you want to {action} this user?")
        confirm.setInformativeText(
            f"User: {user_data['name']}\nCurrent Status: {user_data['status_name'].capitalize()}")

        # Style the confirmation dialog
        confirm.setStyleSheet("""
            QMessageBox {
                background-color: #D6DCE3;
                color: #152238;
                font-size: 14px;
            }
            QMessageBox QLabel {
                color: #152238;
                font-size: 14px;
            }
            QMessageBox QPushButton {
                background-color: #152238;
                color: #FFFFFF;
                border: 1px solid #152238;
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 14px;
                font-weight: bold;
                min-width: 80px;
            }
            QMessageBox QPushButton:hover {
                background-color: #0f1a30;
            }
        """)

        confirm.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)
        confirm.setDefaultButton(QMessageBox.StandardButton.No)

        # Customize button text
        yes_btn = confirm.button(QMessageBox.StandardButton.Yes)
        yes_btn.setText(f"Yes, {action.capitalize()}")

        no_btn = confirm.button(QMessageBox.StandardButton.No)
        no_btn.setText("Cancel")

        if confirm.exec() == QMessageBox.StandardButton.Yes:
            try:
                conn = get_connection()
                cursor = conn.cursor()

                new_status = "inactive" if user_data["status_name"] == "active" else "active"

                # Get status ID
                cursor.execute("SELECT id FROM status WHERE status_name = %s", (new_status,))
                status_result = cursor.fetchone()
                if not status_result:
                    QMessageBox.critical(self, "Error", "Status not found")
                    conn.close()
                    return
                status_id = status_result[0]

                # Update user status
                cursor.execute("UPDATE users SET status_id = %s WHERE id = %s",
                               (status_id, user_data["id"]))

                # Get admin user ID for logging
                cursor.execute("SELECT id FROM users WHERE username = %s", (self.current_user["username"],))
                admin_result = cursor.fetchone()
                admin_id = admin_result[0] if admin_result else None

                # LOG THE ACTIVITY
                if admin_id:
                    cursor.execute("""
                                   INSERT INTO activity_logs (user_id, user_name, action, details)
                                   VALUES (%s, %s, %s, %s)
                                   """, (
                        admin_id,
                        self.current_user["name"],
                        "Updated User",
                        f"Changed status for {user_data['name']} to {new_status}"
                    ))

                conn.commit()
                conn.close()

                # Update local user data
                user_data["status_name"] = new_status

                # Refresh the users list
                self.users = self.user_model.load_all()
                self.load_users_list(self.users)
                self.load_activity_logs_from_db()

                # Show success message
                success_msg = QMessageBox(self)
                success_msg.setIcon(QMessageBox.Icon.Information)
                success_msg.setWindowTitle("Success")
                success_msg.setText(f"User {action}d successfully!")
                success_msg.setStyleSheet("""
                    QMessageBox {
                        background-color: #D6DCE3;
                        color: #152238;
                        font-size: 14px;
                    }
                """)
                success_msg.exec()

            except Exception as e:
                QMessageBox.critical(self, "Database Error", f"Error: {e}")

    def delete_user(self, user_data):
        """Handle delete user button click"""
        from PyQt6.QtWidgets import QMessageBox

        # Create confirmation dialog (same styling as other dialogs)
        delete_dialog = self.create_styled_dialog(
            QMessageBox.Icon.Question,
            "Delete User",
            f"Delete user {user_data['name']}?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )

        # Customize button text
        yes_btn = delete_dialog.button(QMessageBox.StandardButton.Yes)
        yes_btn.setText("Yes, Delete")

        no_btn = delete_dialog.button(QMessageBox.StandardButton.No)
        no_btn.setText("Cancel")

        reply = delete_dialog.exec()

        if reply == QMessageBox.StandardButton.Yes:
            try:
                from Model.database import get_connection
                conn = get_connection()
                cursor = conn.cursor()

                # Check if user is trying to delete themselves
                if user_data["username"] == self.current_user["username"]:
                    QMessageBox.warning(self, "Cannot Delete", "You cannot delete your own account!")
                    conn.close()
                    return

                # Get user ID for logging
                cursor.execute("SELECT id FROM users WHERE username = %s", (self.current_user["username"],))
                admin_result = cursor.fetchone()
                admin_id = admin_result[0] if admin_result else None

                # LOG THE ACTIVITY BEFORE DELETING
                if admin_id:
                    cursor.execute("""
                                   INSERT INTO activity_logs (user_id, user_name, action, details)
                                   VALUES (%s, %s, %s, %s)
                                   """, (
                        admin_id,
                        self.current_user["name"],
                        "Deleted User",
                        f"Deleted user: {user_data['name']} ({user_data['email']})"
                    ))

                # Delete user from database
                cursor.execute("DELETE FROM users WHERE id = %s", (user_data["id"],))
                rows_deleted = cursor.rowcount

                conn.commit()
                conn.close()

                if rows_deleted > 0:
                    # Refresh data
                    self.users = self.user_model.load_all()
                    self.load_users_list(self.users)
                    self.load_activity_logs_from_db()

                    QMessageBox.information(self, "Success",
                                            f"User '{user_data['name']}' has been deleted successfully!")
                else:
                    QMessageBox.warning(self, "Not Found", "User not found in database!")

            except Exception as e:
                QMessageBox.critical(self, "Database Error", f"Error deleting user: {e}")

    # ========== HELPER METHODS ==========

    def create_styled_dialog(self, icon, title, message, buttons=QMessageBox.StandardButton.Ok):
        """Create a styled message box"""
        dialog = QMessageBox(self)
        dialog.setIcon(icon)
        dialog.setWindowTitle(title)
        dialog.setText(message)
        dialog.setStandardButtons(buttons)
        dialog.setStyleSheet(f"""
            QMessageBox {{
                background-color: #D6DCE3;
                color: #152238;
                font-size: 14px;
            }}
            QMessageBox QLabel {{
                color: #152238;
                font-size: 14px;
                font-weight: 500;
            }}
        """)
        return dialog

    def on_resolve_violation(self, violation_data):
        """Handle resolve violation button click - Staff version"""
        from PyQt6.QtWidgets import QMessageBox

        print(f"✅ Resolve violation clicked: {violation_data['vehicle_number']}")

        # Ask for confirmation
        confirm_dialog = QMessageBox(self)
        confirm_dialog.setIcon(QMessageBox.Icon.Question)
        confirm_dialog.setWindowTitle("Resolve Violation")
        confirm_dialog.setText(f"Mark violation for vehicle {violation_data['vehicle_number']} as resolved?")

        # Apply custom styling
        confirm_dialog.setStyleSheet(f"""
            QMessageBox {{
                background-color: #D6DCE3;
                color: #152238;
                font-size: 14px;
            }}
            QMessageBox QLabel {{
                color: #152238;
                font-size: 14px;
                font-weight: 500;
            }}
        """)

        confirm_dialog.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        # Style buttons
        yes_btn = confirm_dialog.button(QMessageBox.StandardButton.Yes)
        yes_btn.setText("Yes, Resolve")
        yes_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #152238;
                color: #FFFFFF;
                border: 2px solid #152238;
                border-radius: 6px;
                padding: 8px 20px;
                font-size: 14px;
                font-weight: bold;
                min-width: 100px;
            }}
            QPushButton:hover {{
                background-color: #0f1a30;
                border: 2px solid #0f1a30;
            }}
        """)

        no_btn = confirm_dialog.button(QMessageBox.StandardButton.No)
        no_btn.setText("Cancel")
        no_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: transparent;
                color: #152238;
                border: 2px solid #152238;
                border-radius: 6px;
                padding: 8px 20px;
                font-size: 14px;
                font-weight: bold;
                min-width: 100px;
            }}
            QPushButton:hover {{
                background-color: rgba(21, 34, 56, 0.1);
                border: 2px solid #152238;
            }}
        """)

        reply = confirm_dialog.exec()

        if reply == QMessageBox.StandardButton.Yes:
            # Resolve through model
            success, message = self.violation_model.resolve(
                violation_data.get("violation_id") or violation_data.get("id"),
                self.current_user.get("id"),
                self.current_user.get("name")
            )

            if success:
                # Refresh data
                self.violations = self.violation_model.load_all()
                self.load_violations_list(self.violations)
                self.load_activity_logs_from_db()

                # Show success message
                success_dialog = QMessageBox(self)
                success_dialog.setIcon(QMessageBox.Icon.Information)
                success_dialog.setWindowTitle("Success")
                success_dialog.setText(f"Violation for {violation_data['vehicle_number']} has been resolved.")
                success_dialog.setStyleSheet(f"""
                    QMessageBox {{
                        background-color: #D6DCE3;
                        color: #152238;
                        font-size: 14px;
                    }}
                """)
                success_dialog.exec()
            else:
                # Show error message
                error_dialog = QMessageBox(self)
                error_dialog.setIcon(QMessageBox.Icon.Warning)
                error_dialog.setWindowTitle("Error")
                error_dialog.setText(message)
                error_dialog.setStyleSheet(f"""
                    QMessageBox {{
                        background-color: #D6DCE3;
                        color: #152238;
                        font-size: 14px;
                    }}
                """)
                error_dialog.exec()

    # ========== OLD METHODS (FOR REFERENCE) ==========

    def _do_export(self, filtered_data, file_path, export_params, processing_dialog):
        """Legacy method - kept for compatibility"""
        print("⚠️ Using legacy export method")
        self.show_export_progress(filtered_data, file_path, export_params)

    def on_export_complete(self, success, message, file_path, dialog):
        """Legacy method - kept for compatibility"""
        print("⚠️ Using legacy completion method")
        self.on_export_finished(success, message)

    def print_violation(self, violation_data):
        """Print violation method - kept for compatibility"""
        print(f"🖨️ Printing violation: {violation_data['vehicle_number']}")
        # This method can be implemented if needed
        QMessageBox.information(self, "Info", "Print functionality not yet implemented")