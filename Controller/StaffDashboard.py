# Controller/StaffDashboardController.py - COMPLETE REWRITE
from PyQt6.QtWidgets import QPushButton
from PyQt6.QtCore import QTimer
from Model.user_model import UserModel
from Model.violation_model import ViolationModel
from View.staff_dashboard_view import StaffDashboardView
from datetime import datetime
import re


class StaffDashboardController:
    def __init__(self, current_user_name, login_callback=None):
        print(f"🚀 Initializing StaffDashboardController for user: {current_user_name}")

        self.current_user_name = current_user_name
        self.login_callback = login_callback

        # Initialize models
        self.user_model = UserModel()
        self.violation_model = ViolationModel()

        # Get user data
        self.user_data = self.user_model.get_current_user_info(current_user_name)
        if not self.user_data:
            raise Exception(f"User '{current_user_name}' not found")

        print(f"✅ User data loaded: {self.user_data['name']} (ID: {self.user_data['id']})")

        # Initialize view
        self.view = StaffDashboardView()
        self.view.current_user_name = current_user_name
        self.view.current_user_id = self.user_data['id']

        # FIRST: Build all pages
        self.initialize_pages()

        # THEN: Connect signals (now buttons exist)
        self.connect_signals()

        # Load initial data
        self.load_initial_data()

        # Show the view
        self.view.show()
        print("✅ StaffDashboardController initialized successfully!")

    def initialize_pages(self):
        """Initialize all pages FIRST so buttons exist"""
        print("\n🏗️ INITIALIZING PAGES...")

        # Load violations FIRST
        print("📥 Loading violations from database...")
        violations = self.violation_model.load_all()  # This loads and stores in self.violation_model.violations

        # Get data for overview page
        print("📊 Getting violation statistics...")
        stats = self.violation_model.get_violation_stats()
        recent = self.violation_model.get_recent_violations(5)
        counts = self.violation_model.get_violation_counts_by_type()

        print(f"📋 Stats: {stats}")
        print(f"📋 Recent: {len(recent)} violations")
        print(f"📋 Type counts: {counts}")

        # Build overview page
        print("📊 Building overview page...")
        self.view.page_overview = self.view.build_overview_page(stats, recent, counts)

        # Build register page
        print("📝 Building register page...")
        self.view.page_register = self.view.build_register_page()

        # Build view page
        print("👁️ Building view page...")
        self.view.page_view = self.view.build_view_page()

        # Build account page with user data
        print("👤 Building account page...")
        safe_user_details = {
            'name': self.user_data.get('name', 'Unknown User'),
            'username': self.user_data.get('username', self.current_user_name),
            'email': self.user_data.get('email', ''),
            'role': self.user_data.get('role', 'staff'),
            'status': self.user_data.get('status_name', 'active')
        }
        self.view.page_account = self.view.build_account_page(safe_user_details)

        # Show initial page
        self.view.switch_tab(self.view.btn_overview, "overview", self.view.page_overview)
        print("✅ All pages initialized!")

    def connect_signals(self):
        """Connect ALL view signals to controller methods"""
        print("\n🔌 CONNECTING SIGNALS...")

        # ========== NAVIGATION BUTTONS ==========
        print("📌 Connecting navigation buttons...")
        self.view.btn_overview.clicked.connect(
            lambda: self.switch_to_page("overview", self.view.page_overview, self.view.btn_overview)
        )
        self.view.btn_register.clicked.connect(
            lambda: self.switch_to_page("register", self.view.page_register, self.view.btn_register)
        )
        self.view.btn_view.clicked.connect(
            lambda: self.switch_to_page("view", self.view.page_view, self.view.btn_view)
        )
        self.view.btn_account.clicked.connect(
            lambda: self.switch_to_page("account", self.view.page_account, self.view.btn_account)
        )
        print("✅ Navigation signals connected")

        # ========== REGISTER PAGE ==========
        print("🔗 Connecting register page signals...")
        if hasattr(self.view, 'submit_violation_btn') and self.view.submit_violation_btn:
            self.view.submit_violation_btn.clicked.connect(self.on_register_violation)
            print("✅ submit_violation_btn connected")
        else:
            print("❌ submit_violation_btn not found!")

        # ========== VIEW PAGE ==========
        print("🔗 Connecting view page signals...")
        if hasattr(self.view, 'search_input') and self.view.search_input:
            self.view.search_input.textChanged.connect(self.on_search_changed)
            print("✅ search_input connected")
        else:
            print("❌ search_input not found!")

        if hasattr(self.view, 'status_filter') and self.view.status_filter:
            self.view.status_filter.currentTextChanged.connect(self.on_filter_changed)
            print("✅ status_filter connected")
        else:
            print("❌ status_filter not found!")

        # ========== ACCOUNT PAGE ==========
        print("🔗 Connecting account page signals...")
        # Connect account page buttons directly (they are now attributes)
        if hasattr(self.view, 'save_account_btn') and self.view.save_account_btn:
            self.view.save_account_btn.clicked.connect(self.on_save_account)
            print("✅ save_account_btn connected")
        else:
            print("❌ save_account_btn not found!")

        if hasattr(self.view, 'logout_btn') and self.view.logout_btn:
            self.view.logout_btn.clicked.connect(self.on_logout)
            print("✅ logout_btn connected")
        else:
            print("❌ logout_btn not found!")

        print("✅ All signals connected!")

    def switch_to_page(self, page_name, page_widget, button):
        """Switch to a different page"""
        print(f"\n🔄 Switching to {page_name} page...")

        if page_name == "view":
            # Load violations for view page
            self.violation_model.load_all()
            all_violations = self.violation_model.violations
            self.view.display_violations_list(all_violations)

            # Connect action buttons after displaying
            QTimer.singleShot(100, self.connect_violation_actions)

        self.view.switch_tab(button, page_name, page_widget)
        print(f"✅ Switched to {page_name} page")

    def load_initial_data(self):
        """Load initial data from models"""
        print("\n📥 Loading initial data...")

        # Load violations
        self.violation_model.load_all()
        print(f"✅ Loaded {len(self.violation_model.violations)} violations")

        # Start on overview page
        self.view.switch_tab(self.view.btn_overview, "overview", self.view.page_overview)
        print("✅ Initial data loaded")

    # ================ VIOLATION HANDLERS ================

    def on_register_violation(self):
        """Handle violation registration"""
        print("\n🚀 SUBMIT BUTTON CLICKED!")

        # Get data from view
        form_data = self.view.get_register_form_data()
        print(f"📝 Form data: {form_data}")

        if not form_data:
            self.view.show_error_message("Form data not available")
            return

        # Convert form data to violation data format
        violation_data = {
            'vehicle_number': form_data['vehicle'],
            'violation_name': form_data['violation'],
            'location': form_data['location'],
            'violation_date': form_data['date'],
            'violation_time': form_data['time'],
            'fine_amount': form_data['fine']
        }

        # Validate data
        if not self.validate_violation_data(violation_data):
            print("❌ Validation failed")
            return

        # Add user info for logging
        violation_data['registered_by_user_id'] = self.user_data['id']
        print(f"👤 Adding user ID: {self.user_data['id']}")

        # Save through model
        print("💾 Saving violation to database...")
        success, message = self.violation_model.save(violation_data)

        # Show result
        if success:
            print("✅ Violation saved successfully!")
            self.view.show_success_message(message)
            self.view.clear_register_form()
        else:
            print(f"❌ Failed to save violation: {message}")
            self.view.show_error_message(message)

    def validate_violation_data(self, data):
        """Validate violation form data"""
        print("🔍 Validating violation data...")

        # Check required fields
        required_fields = ['vehicle_number', 'violation_name', 'location', 'fine_amount']
        missing_fields = []

        for field in required_fields:
            if not data.get(field):
                missing_fields.append(field.replace('_', ' ').title())

        if missing_fields:
            error_msg = f"Missing required fields:\n• " + "\n• ".join(missing_fields)
            print(f"❌ Validation error: {error_msg}")
            self.view.show_error_message(error_msg)
            return False

        # Validate vehicle format
        if not re.match(r'^[A-Z]{3}-\d{3}$', data['vehicle_number']):
            print("❌ Invalid vehicle format")
            self.view.show_error_message("Vehicle Number must be in format 'ABC-123'")
            return False

        # Validate fine amount
        try:
            fine = float(data['fine_amount'])
            if fine <= 0:
                print("❌ Fine amount must be positive")
                self.view.show_error_message("Fine amount must be positive")
                return False
            data['fine_amount'] = fine
            print(f"💰 Fine amount validated: ${fine:.2f}")
        except ValueError:
            print("❌ Invalid fine amount format")
            self.view.show_error_message("Invalid fine amount")
            return False

        print("✅ Validation passed")
        return True

    def on_search_changed(self):
        """Handle search input changes"""
        search_text = self.view.search_input.text()
        print(f"🔍 Search changed: '{search_text}'")
        self.filter_and_display_violations()

    def on_filter_changed(self):
        """Handle status filter changes"""
        filter_text = self.view.status_filter.currentText()
        print(f"🔍 Filter changed: '{filter_text}'")
        self.filter_and_display_violations()

    def filter_and_display_violations(self):
        """Filter violations and update display"""
        print("🔍 Filtering violations...")

        if not hasattr(self.view, 'search_input') or not hasattr(self.view, 'status_filter'):
            print("⚠️ Search/filter widgets not found")
            return

        # Get search/filter state
        search_text = self.view.search_input.text()
        status_filter = self.view.status_filter.currentText()

        print(f"📊 Search: '{search_text}', Filter: '{status_filter}'")

        # Get filtered data from model
        filtered = self.violation_model.search_and_filter(search_text, status_filter)
        print(f"📋 Found {len(filtered)} matching violations")

        # Update view
        self.view.display_violations_list(filtered)

        # Reconnect action buttons
        QTimer.singleShot(100, self.connect_violation_actions)

    def connect_violation_actions(self):
        """Connect action buttons for all violations"""
        print("🔗 Connecting violation action buttons...")

        if not hasattr(self.view, 'violation_items') or not self.view.violation_items:
            print("⚠️ No violation items found to connect")
            return

        print(f"📋 Found {len(self.view.violation_items)} violation items")

        for widget in self.view.violation_items:
            if hasattr(widget, 'violation_data'):
                violation_data = widget.violation_data
                violation_id = violation_data.get('violation_id') or violation_data.get('id')

                # Add action buttons to the widget
                self.view.add_violation_action_buttons(widget, violation_data)

                # Connect edit button
                if hasattr(widget, 'edit_btn') and violation_id:
                    try:
                        widget.edit_btn.clicked.disconnect()
                    except:
                        pass
                    widget.edit_btn.clicked.connect(
                        lambda checked, vid=violation_id: self.on_edit_violation(vid)
                    )

                # Connect resolve button
                if hasattr(widget, 'resolve_btn') and violation_id and widget.resolve_btn.isEnabled():
                    try:
                        widget.resolve_btn.clicked.disconnect()
                    except:
                        pass
                    widget.resolve_btn.clicked.connect(
                        lambda checked, vid=violation_id: self.on_resolve_violation(vid)
                    )

                # Connect print button
                if hasattr(widget, 'print_btn') and violation_id:
                    try:
                        widget.print_btn.clicked.disconnect()
                    except:
                        pass
                    widget.print_btn.clicked.connect(
                        lambda checked, vid=violation_id: self.on_print_violation(vid)
                    )

        print("✅ Violation action buttons connected")

    # ================ ACCOUNT HANDLERS ================

    def on_save_account(self):
        """Handle account save"""
        print("\n💾 Save Account button clicked!")

        # Get data from view
        account_data = self.view.get_account_form_data()
        print(f"📝 Account data: {account_data}")

        # Validate
        if not account_data['name']:
            print("❌ Name cannot be empty")
            self.view.show_error_message("Name cannot be empty")
            return

        new_pass = account_data['new_password']
        confirm_pass = account_data['confirm_password']

        if new_pass:
            if new_pass != confirm_pass:
                print("❌ Passwords do not match")
                self.view.show_error_message("Passwords do not match")
                return

            if len(new_pass) < 6:
                print("❌ Password too short")
                self.view.show_error_message("Password must be at least 6 characters")
                return

        # Update through model
        print("💾 Updating user profile in database...")
        success, message = self.user_model.update_user_profile(
            self.current_user_name,
            account_data['name'],
            new_pass if new_pass else None
        )

        # Show result
        if success:
            print("✅ Account updated successfully!")
            self.view.show_success_message(message)
            self.view.clear_account_password_fields()
        else:
            print(f"❌ Failed to update account: {message}")
            self.view.show_error_message(message)

    def on_logout(self):
        """Handle logout"""
        print("\n👋 Logout button clicked!")

        if self.view.confirm_logout():
            print("✅ User confirmed logout")
            self.view.close()
            if self.login_callback:
                print("🔄 Calling login callback...")
                self.login_callback()
        else:
            print("❌ Logout cancelled")

    # ================ VIOLATION ACTION HANDLERS ================

    def on_edit_violation(self, violation_id):
        """Handle edit violation request"""
        print(f"\n✏️ Edit violation clicked: ID {violation_id}")

        # Get violation data from model
        violation = self.violation_model.get_violation_by_id(violation_id)
        if not violation:
            print(f"❌ Violation {violation_id} not found")
            self.view.show_error_message("Violation not found")
            return

        print(f"📝 Editing violation: {violation['vehicle_number']}")

        # Create and show edit dialog
        dlg = self.view.create_edit_violation_dialog(violation)

        # Add Save and Cancel buttons
        from PyQt6.QtWidgets import QPushButton

        save_btn = QPushButton("Save Changes")
        save_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #152238;
                color: white;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: bold;
                font-size: 14px;
            }}
            QPushButton:hover {{
                background-color: #0f1a30;
            }}
        """)

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #6B7280;
                color: white;
                border-radius: 8px;
                padding: 10px 20px;
                font-weight: bold;
                font-size: 14px;
            }}
            QPushButton:hover {{
                background-color: #4B5563;
            }}
        """)

        # Connect save button
        def save_handler():
            inputs = dlg.inputs
            updated_data = {
                "vehicle_number": inputs["vehicle"].text().strip(),
                "violation_name": inputs["violation"].currentText(),
                "location": inputs["location"].text().strip(),
                "violation_date": inputs["date"].text().strip(),
                "violation_time": inputs["time"].text().strip(),
                "fine_amount": float(inputs["fine"].text().strip()),
                "status": "resolved" if inputs["status"].currentText() == "Resolved" else "pending"
            }
            self.save_edited_violation(violation_id, updated_data)
            dlg.accept()

        save_btn.clicked.connect(save_handler)
        cancel_btn.clicked.connect(dlg.reject)

        # Add buttons to dialog
        dlg.button_layout.addStretch()
        dlg.button_layout.addWidget(cancel_btn)
        dlg.button_layout.addWidget(save_btn)

        # Show dialog
        dlg.exec()

    def save_edited_violation(self, violation_id, updated_data):
        """Save edited violation"""
        print(f"\n💾 Saving edited violation {violation_id}...")

        # Add user info for logging
        updated_data['user_id'] = self.user_data['id']
        updated_data['user_name'] = self.user_data['name']

        # Save through model
        success, message = self.violation_model.update(violation_id, updated_data)

        # Show result
        if success:
            print("✅ Violation updated successfully!")
            self.view.show_success_message(message)
            self.filter_and_display_violations()
        else:
            print(f"❌ Failed to update violation: {message}")
            self.view.show_error_message(message)

    def on_resolve_violation(self, violation_id):
        """Handle resolve violation"""
        print(f"\n✅ Resolve violation clicked: ID {violation_id}")

        # Get violation data
        violation = self.violation_model.get_violation_by_id(violation_id)
        if not violation:
            print(f"❌ Violation {violation_id} not found")
            self.view.show_error_message("Violation not found")
            return

        print(f"📝 Resolving violation: {violation['vehicle_number']}")

        # Ask for confirmation
        if self.view.confirm_resolve(violation):
            print("✅ User confirmed resolve")

            # Resolve through model
            success, message = self.violation_model.resolve(
                violation_id,
                self.user_data['id'],
                self.user_data['name']
            )

            # Show result
            if success:
                print("✅ Violation resolved successfully!")
                self.view.show_success_message(message)
                self.filter_and_display_violations()
            else:
                print(f"❌ Failed to resolve violation: {message}")
                self.view.show_error_message(message)
        else:
            print("❌ Resolve cancelled by user")

    def on_print_violation(self, violation_id):
        """Handle print violation"""
        print(f"\n🖨️ Print violation clicked: ID {violation_id}")

        # Get violation data
        violation = self.violation_model.get_violation_by_id(violation_id)
        if not violation:
            print(f"❌ Violation {violation_id} not found")
            self.view.show_error_message("Violation not found")
            return

        print(f"📝 Printing violation: {violation['vehicle_number']}")

        # Generate print file
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"violation_{violation['vehicle_number']}_{timestamp}.txt"

        try:
            with open(filename, 'w', encoding='utf-8') as file:
                file.write("=" * 50 + "\n")
                file.write("         TRAFFIC VIOLATION TICKET\n")
                file.write("=" * 50 + "\n\n")

                file.write(f"Vehicle Number: {violation['vehicle_number']}\n")
                file.write(f"Violation Type: {violation['violation_name']}\n")
                file.write(f"Location:       {violation['location']}\n")
                file.write(f"Date:           {violation['violation_date']}\n")
                file.write(f"Time:           {violation['violation_time']}\n")
                file.write(f"Fine Amount:    ${violation['fine_amount']:.2f}\n")
                file.write(f"Status:         {violation.get('status_name', 'pending').capitalize()}\n")
                file.write(f"Registered By:  {self.user_data['name']}\n")
                file.write(f"Printed On:     {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                file.write("\n" + "=" * 50 + "\n")
                file.write("   IMPORTANT: Please settle this fine within 30 days\n")
                file.write("=" * 50 + "\n")

            print(f"✅ Ticket saved as: {filename}")
            self.view.show_success_message(f"Ticket saved as:\n{filename}")

        except Exception as e:
            print(f"❌ Failed to save ticket: {str(e)}")
            self.view.show_error_message(f"Failed to save ticket: {str(e)}")

    # Helper method for backward compatibility
    def set_violations_data(self, violations):
        """Set violations data (for backward compatibility)"""
        self.view.display_violations_list(violations)

