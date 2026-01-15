# View/admin_dashboard_view.py - ORIGINAL VERSION (No extra methods)
from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QFrame, QScrollArea, QLineEdit, QComboBox, QFormLayout,
    QDateEdit, QTimeEdit, QSizePolicy, QMessageBox, QDialog, QButtonGroup, QRadioButton, QCheckBox, QGroupBox,
    QFileDialog, QApplication, QProgressDialog
)
from PyQt6.QtCore import Qt, QDate, QTime, QSize, QRegularExpression, QTimer
from PyQt6.QtGui import QFont, QIcon, QRegularExpressionValidator, QIntValidator
from matplotlib.backends.backend_qtagg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import os

PRIMARY = "#D6DCE3"
DARK = "#152238"
LIGHT = "#FFFFFF"

ACTION_COLORS = {
    "Created Violation": "#2563EB",  # blue
    "Updated Violation": "#F59E0B",  # amber
    "Resolved Violation": "#10B981",  # green
    "Deleted Violation": "#DC2626",  # red
    "Created User": "#8B5CF6",  # purple
    "Updated User": "#F59E0B",  # amber
    "Deleted User": "#DC2626"  # red
}


class AdminDashboardView(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Admin Dashboard")
        self.setStyleSheet(f"background-color:{PRIMARY};")

        # UI State
        self.active_tab_button = None

        # Initialize UI elements that will be accessed by controller
        self.btn_overview = None
        self.btn_register = None
        self.btn_view = None
        self.btn_logs = None
        self.btn_users = None
        self.btn_account = None

        self.search_input = None
        self.status_filter = None
        self.name_input = None
        self.new_pass_input = None
        self.confirm_pass_input = None

        # Setup UI
        self.setup_ui()

    def setup_ui(self):
        """Setup the main UI structure"""
        # ================= ROOT LAYOUT =================
        root = QVBoxLayout(self)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # ================= NAVIGATION BAR =================
        top_container = QFrame()
        top_container.setStyleSheet(f"background-color: {PRIMARY};")
        top_layout = QVBoxLayout(top_container)
        top_layout.setContentsMargins(0, 0, 0, 0)
        top_layout.setSpacing(0)

        nav_card = QFrame()
        nav_card.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 20px;
                margin: 8px 24px;
            }
        """)
        nav_layout = QHBoxLayout(nav_card)
        nav_layout.setContentsMargins(8, 6, 8, 6)
        nav_layout.setSpacing(4)

        # Navigation buttons
        self.btn_overview = QPushButton(" Overview")
        self.btn_register = QPushButton(" Register Violation")
        self.btn_view = QPushButton(" View Violations")
        self.btn_logs = QPushButton(" Activity Log")
        self.btn_users = QPushButton(" User Management")
        self.btn_account = QPushButton(" Account Management")

        # Set icons (icons should exist in icons/ folder)
        self.btn_overview.setIcon(QIcon("icons/overview.png"))
        self.btn_register.setIcon(QIcon("icons/add.png"))
        self.btn_view.setIcon(QIcon("icons/list.png"))
        self.btn_logs.setIcon(QIcon("icons/activity.png"))
        self.btn_users.setIcon(QIcon("icons/users.png"))
        self.btn_account.setIcon(QIcon("icons/account.png"))

        # Initial active tab
        self.style_tab(self.btn_overview, True)
        self.active_tab_button = self.btn_overview

        # Style the rest as inactive
        for btn in (self.btn_register, self.btn_view, self.btn_logs, self.btn_users, self.btn_account):
            self.style_tab(btn, False)

        nav_layout.addWidget(self.btn_overview)
        nav_layout.addWidget(self.btn_register)
        nav_layout.addWidget(self.btn_view)
        nav_layout.addWidget(self.btn_logs)
        nav_layout.addWidget(self.btn_users)
        nav_layout.addWidget(self.btn_account)

        top_layout.addWidget(nav_card)
        root.addWidget(top_container)

        # ================= MAIN CONTENT AREA =================
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QScrollArea > QWidget > QWidget {
                background-color: transparent;
            }
        """)
        root.addWidget(scroll, stretch=1)

        self.scroll_widget = QWidget()
        scroll.setWidget(self.scroll_widget)

        self.scroll_layout = QVBoxLayout(self.scroll_widget)
        self.scroll_layout.setContentsMargins(20, 12, 20, 12)
        self.scroll_layout.setSpacing(15)

        # ================= PAGES =================
        self.page_overview = None
        self.page_register = None
        self.page_view = None
        self.page_users = None
        self.page_logs = None
        self.page_account = None

    def switch_tab(self, button, page_name, page_widget):
        """Switch between tabs (called by controller)"""
        if self.active_tab_button:
            self.style_tab(self.active_tab_button, False)
        self.style_tab(button, True)
        self.active_tab_button = button

        # Clear current page
        while self.scroll_layout.count():
            item = self.scroll_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)

        # Show the requested page
        self.scroll_layout.addWidget(page_widget)

    def style_tab(self, btn, is_active=False):
        """Style tab buttons"""
        btn.setMinimumHeight(40)
        btn.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)
        btn.setCursor(Qt.CursorShape.PointingHandCursor)

        if is_active:
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {DARK};
                    color: {LIGHT};
                    border: 1px solid {DARK};
                    border-radius: 18px;
                    padding: 8px 16px;
                    font-size: 14px;
                    font-weight: bold;
                    text-align: left;
                }}
            """)
        else:
            btn.setStyleSheet(f"""
                QPushButton {{
                    background-color: {LIGHT};
                    color: {DARK};
                    border: 1px solid transparent;
                    border-radius: 18px;
                    padding: 8px 16px;
                    font-size: 14px;
                    font-weight: bold;
                    text-align: left;
                }}
                QPushButton:hover {{
                    background-color: rgba(21, 34, 56, 0.06);
                    border: 1px solid rgba(21, 34, 56, 0.25);
                }}
            """)

    # ========= PAGE BUILDING METHODS =========

    def build_overview_page(self, violations=None, users=None):
        """Build overview page UI"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(16)
        layout.setContentsMargins(0, 0, 0, 0)

        stat_row = QHBoxLayout()
        stat_row.setSpacing(12)

        # Calculate statistics
        total_violations = len(violations) if violations else 0
        pending_count = sum(1 for v in violations if v.get("status_name") == "pending") if violations else 0
        resolved_count = sum(1 for v in violations if v.get("status_name") == "resolved") if violations else 0
        total_fines = sum(float(v.get("fine_amount", 0)) for v in violations) if violations else 0
        total_users = len(users) if users else 0
        active_users = sum(1 for u in users if u.get("status_name") == "active") if users else 0

        stat_row.addWidget(self.create_stat_card("Total Violations", str(total_violations)))
        stat_row.addWidget(self.create_stat_card("Pending", str(pending_count)))
        stat_row.addWidget(self.create_stat_card("Resolved", str(resolved_count)))
        stat_row.addWidget(self.create_stat_card("Total Fines", f"${total_fines:.2f}"))
        stat_row.addWidget(self.create_stat_card("Total Staffs", str(total_users)))
        stat_row.addWidget(self.create_stat_card("Active Staffs", str(active_users)))

        layout.addLayout(stat_row)

        # Two-column layout for charts
        chart_row = QHBoxLayout()
        chart_row.setSpacing(12)

        # Left column: Violations Summary
        left_column = QVBoxLayout()
        left_column.setSpacing(12)
        left_column.addWidget(self.build_violations_summary(violations))
        left_column.addStretch()

        # Right column: Pie Chart
        right_column = QVBoxLayout()
        right_column.setSpacing(12)
        right_column.addWidget(self.build_pie_chart(violations))
        right_column.addStretch()

        chart_row.addLayout(left_column, stretch=1)
        chart_row.addLayout(right_column, stretch=1)

        layout.addLayout(chart_row, stretch=1)

        return page

    def create_stat_card(self, title, value):
        """Create a stat card UI component"""
        frame = QFrame()
        frame.setMinimumHeight(120)
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: {LIGHT};
                border-radius: 16px;
                border: 1px solid #E5E7EB;
            }}
        """)

        v = QVBoxLayout(frame)
        v.setContentsMargins(16, 10, 16, 10)

        t = QLabel(title)
        t.setStyleSheet(f"""
            color: {DARK};
            font-size: 14px;
            font-weight: 500;
            border: none;
        """)

        val = QLabel(value)
        val.setStyleSheet(f"""
            color: {DARK};
            font-size: 26px;
            font-weight: bold;
            border: none;
        """)

        v.addWidget(t)
        v.addStretch()
        v.addWidget(val)
        return frame

    def build_violations_summary(self, violations=None):
        """Build violations summary UI"""
        frame = QFrame()
        frame.setMinimumHeight(280)
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: {LIGHT};
                border-radius: 16px;
                border: 1px solid #E5E7EB;
            }}
        """)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(10)

        title = QLabel("Recent Violations")
        title.setStyleSheet(f"""
            color: {DARK};
            font-size: 16px;
            font-weight: bold;
            border: none;
        """)
        layout.addWidget(title)

        if not violations:
            empty_container = QWidget()
            empty_layout = QVBoxLayout(empty_container)
            empty_layout.setContentsMargins(0, 30, 0, 30)
            empty_layout.addStretch()

            empty_icon = QLabel("📄")
            empty_icon.setStyleSheet("font-size: 48px; border: none;")
            empty_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty_layout.addWidget(empty_icon)

            empty_message = QLabel("No violations recorded yet")
            empty_message.setStyleSheet(f"color: {DARK}; font-size: 14px; font-weight: 500;")
            empty_message.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty_layout.addWidget(empty_message)

            empty_layout.addStretch()
            layout.addWidget(empty_container, stretch=1)
        else:
            violations_widget = QWidget()
            violations_widget.setStyleSheet("background-color: transparent;")
            violations_layout = QVBoxLayout(violations_widget)
            violations_layout.setContentsMargins(0, 0, 0, 0)
            violations_layout.setSpacing(10)

            recent_violations = violations[-5:] if len(violations) > 5 else violations
            recent_violations.reverse()

            for i, violation in enumerate(recent_violations):
                item_widget = QWidget()
                item_widget.setFixedHeight(55)
                item_widget.setStyleSheet("background-color: transparent;")
                item_layout = QVBoxLayout(item_widget)
                item_layout.setContentsMargins(0, 0, 0, 0)
                item_layout.setSpacing(4)

                vehicle_label = QLabel(violation["vehicle_number"])
                vehicle_label.setStyleSheet(f"""
                    color: {DARK};
                    font-size: 14px;
                    font-weight: bold;
                    border: none;
                """)
                item_layout.addWidget(vehicle_label)

                type_label = QLabel(violation["violation_name"])
                type_label.setStyleSheet("color: #6B7280; font-size: 12px; border: none;")
                item_layout.addWidget(type_label)

                bottom_widget = QWidget()
                bottom_widget.setStyleSheet("background-color: transparent;")
                bottom_layout = QHBoxLayout(bottom_widget)
                bottom_layout.setContentsMargins(0, 0, 0, 0)

                date_label = QLabel(violation["violation_date"])
                date_label.setStyleSheet("color: #6B7280; font-size: 11px; border: none;")
                bottom_layout.addWidget(date_label)
                bottom_layout.addSpacing(5)

                dot_label = QLabel("•")
                dot_label.setStyleSheet("color: #D1D5DB; font-size: 10px; border: none;")
                bottom_layout.addWidget(dot_label)
                bottom_layout.addSpacing(5)

                status_text = violation.get("status_name", "pending")
                if status_text == "pending":
                    status_display = "Pending"
                elif status_text == "resolved":
                    status_display = "Resolved"
                else:
                    status_display = status_text.capitalize()

                status_label = QLabel(status_display)
                status_label.setStyleSheet(f"color: {DARK}; font-size: 11px; font-weight: bold; border: none;")
                bottom_layout.addWidget(status_label)
                bottom_layout.addStretch()

                item_layout.addWidget(bottom_widget)

                if i < len(recent_violations) - 1:
                    separator = QFrame()
                    separator.setFrameShape(QFrame.Shape.HLine)
                    separator.setStyleSheet("background-color: #E5E7EB;")
                    separator.setFixedHeight(1)
                    item_layout.addWidget(separator)

                violations_layout.addWidget(item_widget)

            violations_layout.addStretch()
            layout.addWidget(violations_widget, stretch=1)

        return frame

    # Add this method to your AdminDashboardView class (in admin_dashboard_view.py)
    # Right after the build_pie_chart method

    def build_pie_chart(self, violations=None):
        """Build pie chart UI with export button"""
        frame = QFrame()
        frame.setMinimumHeight(320)
        frame.setStyleSheet(f"""
            QFrame {{
                background-color: {LIGHT};
                border-radius: 16px;
                border: 1px solid #E5E7EB;
            }}
        """)

        layout = QVBoxLayout(frame)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(10)

        # Title and Export Button Container
        title_container = QWidget()
        title_container.setStyleSheet("background-color: transparent;")
        title_layout = QHBoxLayout(title_container)
        title_layout.setContentsMargins(0, 0, 0, 0)

        # Left side: Title
        title_label = QLabel("Violations by Type")
        title_label.setStyleSheet(f"""
            color: {DARK};
            font-size: 16px;
            font-weight: bold;
            border: none;
        """)
        title_layout.addWidget(title_label)
        title_layout.addStretch()

        # Right side: Export Button - FIXED ICON PATH
        self.export_chart_btn = QPushButton(" Export")
        export_icon_path = self.get_icon_path("export.png")
        if export_icon_path:
            self.export_chart_btn.setIcon(QIcon(export_icon_path))
        self.export_chart_btn.setIconSize(QSize(16, 16))
        self.export_chart_btn.setFixedHeight(32)
        self.export_chart_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {DARK};
                color: {LIGHT};
                border: 1px solid #152238;
                border-radius: 8px;
                padding: 6px 12px;
                font-size: 13px;
                font-weight: 500;
            }}
            QPushButton:hover {{
                background-color: #021939;
                border:  #021939;
            }}
            QPushButton:pressed {{
                background-color: #E5E7EB;
            }}
        """)
        self.export_chart_btn.setToolTip("Export chart and data")
        title_layout.addWidget(self.export_chart_btn)

        layout.addWidget(title_container)

        subtitle = QLabel("Distribution of different violation types")
        subtitle.setStyleSheet("font-size: 12px; color: #6B7280; border: none;")
        layout.addWidget(subtitle)

        # Store violations for export
        self.pie_chart_violations = violations

        # Create the pie chart
        canvas = self.create_pie_chart_canvas(violations)
        canvas.setMinimumHeight(220)
        layout.addWidget(canvas)

        return frame

    def create_pie_chart_canvas(self, violations=None):
        """Create matplotlib pie chart canvas"""
        fig = Figure(figsize=(6, 3))
        ax = fig.add_subplot(111)

        if not violations:
            ax.text(0.5, 0.5, 'No violations recorded',
                    horizontalalignment='center', verticalalignment='center',
                    transform=ax.transAxes, fontsize=12, color=DARK)
            ax.set_axis_off()
        else:
            violation_counts = {}
            for violation in violations:
                violation_type = violation["violation_name"]
                violation_counts[violation_type] = violation_counts.get(violation_type, 0) + 1

            labels = list(violation_counts.keys())
            sizes = list(violation_counts.values())

            colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7',
                      '#DDA0DD', '#98D8C8', '#F7DC6F', '#BB8FCE', '#85C1E9']

            if len(labels) > len(colors):
                import colorsys
                for i in range(len(labels) - len(colors)):
                    hue = i / max(len(labels) - len(colors), 1)
                    rgb = colorsys.hsv_to_rgb(hue, 0.7, 0.9)
                    colors.append('#{:02x}{:02x}{:02x}'.format(
                        int(rgb[0] * 255), int(rgb[1] * 255), int(rgb[2] * 255)))

            wedges, texts, autotexts = ax.pie(sizes, labels=labels, colors=colors[:len(labels)],
                                              autopct='%1.1f%%', startangle=90,
                                              textprops={'fontsize': 9})

            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')
                autotext.set_fontsize(8)

            for text in texts:
                text.set_fontsize(9)
                text.set_color(DARK)

            ax.axis('equal')
            ax.set_title(f'Total Violations: {len(violations)}',
                         fontsize=11, color=DARK, pad=10)

        fig.set_facecolor(LIGHT)
        ax.set_facecolor(LIGHT)
        fig.tight_layout()

        return FigureCanvas(fig)

    def build_register_page(self):
        """Build register violation page UI"""
        page = QWidget()
        container = QFrame()
        container_layout = QVBoxLayout(container)
        container_layout.setContentsMargins(0, 0, 0, 0)

        grid = QHBoxLayout()
        grid.setSpacing(20)

        left_column = QFormLayout()
        left_column.setSpacing(12)

        right_column = QFormLayout()
        right_column.setSpacing(12)

        # Vehicle Number field with regex validator
        vehicle_input = QLineEdit()
        vehicle_input.setPlaceholderText("e.g., ABC-123")
        regex = QRegularExpression("^[A-Z]{3}-\\d{3}$")
        validator = QRegularExpressionValidator(regex)
        vehicle_input.setValidator(validator)

        # Violation field - QComboBox
        violation_input = QComboBox()
        violation_input.addItems([
            "Reckless Driving",
            "D.U.I",
            "Speeding",
            "No Seatbelt",
            "Running Red Lights",
            "Illegal Parking",
            "Others"
        ])
        violation_input.setCurrentIndex(-1)

        # Location field
        location_input = QLineEdit()
        location_input.setPlaceholderText("e.g., Main Street, Downtown")

        # Date field
        date_input = QDateEdit()
        date_input.setDate(QDate.currentDate())
        date_input.setDisplayFormat("dd/MM/yyyy")

        # Time field
        time_input = QTimeEdit()
        time_input.setTime(QTime.currentTime())
        time_input.setDisplayFormat("hh:mm AP")

        # Fine Amount field with integer validator
        fine_input = QLineEdit()
        fine_input.setPlaceholderText("e.g., 150")
        fine_validator = QIntValidator(0, 1000000)
        fine_input.setValidator(fine_validator)

        # Store fields for controller access
        self.register_fields = {
            "vehicle": vehicle_input,
            "violation": violation_input,
            "location": location_input,
            "date": date_input,
            "time": time_input,
            "fine": fine_input
        }

        # Style all fields
        for widget in [vehicle_input, location_input, date_input, time_input, fine_input]:
            widget.setStyleSheet(f"""
                background: {LIGHT};
                color: {DARK};
                border: 1px solid #cccccc;
                border-radius: 8px;
                padding: 8px;
                font-size: 14px;
            """)

        violation_input.setStyleSheet(f"""
            QComboBox {{
                background: {LIGHT};
                color: {DARK};
                border: 1px solid #cccccc;
                border-radius: 8px;
                padding: 8px;
                font-size: 14px;
            }}
            QComboBox::drop-down {{
                border: none;
                padding-right: 8px;
            }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid {DARK};
            }}
            QComboBox QAbstractItemView {{
                background: {LIGHT};
                color: {DARK};
                border: 1px solid #cccccc;
                border-radius: 8px;
                selection-background-color: {DARK};
                selection-color: {LIGHT};
            }}
        """)

        field_list = [
            ("Vehicle Number:", vehicle_input),
            ("Violation:", violation_input),
            ("Location:", location_input),
            ("Date:", date_input),
            ("Time:", time_input),
            ("Fine Amount:", fine_input)
        ]

        mid_point = (len(field_list) + 1) // 2

        for label, widget in field_list[:mid_point]:
            label_widget = QLabel(label)
            label_widget.setStyleSheet(f"color: {DARK}; font-size: 14px; font-weight: bold;")
            left_column.addRow(label_widget, widget)

        for label, widget in field_list[mid_point:]:
            label_widget = QLabel(label)
            label_widget.setStyleSheet(f"color: {DARK}; font-size: 14px; font-weight: bold;")
            right_column.addRow(label_widget, widget)

        grid.addLayout(left_column)
        grid.addLayout(right_column)
        container_layout.addLayout(grid)
        container_layout.addSpacing(20)

        submit_container = QHBoxLayout()
        submit_container.addStretch()

        self.submit_violation_btn = QPushButton("Submit Violation")
        self.submit_violation_btn.setMinimumSize(200, 45)
        self.submit_violation_btn.setStyleSheet(f"""
            QPushButton {{
                background: {DARK};
                color: {LIGHT};
                border-radius: 8px;
                font-weight: bold;
                font-size: 15px;
            }}
            QPushButton:hover {{
                background: #0f1a30;
            }}
        """)

        submit_container.addWidget(self.submit_violation_btn)
        submit_container.addStretch()
        container_layout.addLayout(submit_container)

        layout = QVBoxLayout(page)
        layout.setContentsMargins(50, 30, 50, 30)

        form_card = QFrame()
        form_card.setStyleSheet(f"""
            QFrame {{
                background-color: {LIGHT};
                border-radius: 16px;
            }}
        """)

        card_layout = QVBoxLayout(form_card)
        card_layout.setContentsMargins(30, 25, 30, 25)

        title = QLabel("Register New Violation")
        title.setStyleSheet(f"font-size: 22px; font-weight: bold; color: {DARK}; margin-bottom: 5px;")

        subtitle = QLabel("Fill in the details below to register a traffic violation")
        subtitle.setStyleSheet("font-size: 14px; color: #6B7280; margin-bottom: 20px;")

        card_layout.addWidget(title)
        card_layout.addWidget(subtitle)
        card_layout.addWidget(container)

        layout.addWidget(form_card)

        return page

    def get_register_form_data(self):
        """Get data from register form (called by controller)"""
        if not hasattr(self, 'register_fields'):
            return None

        vehicle = self.register_fields["vehicle"].text().strip()
        violation = self.register_fields["violation"].currentText().strip()
        location = self.register_fields["location"].text().strip()
        date = self.register_fields["date"].date().toString("yyyy-MM-dd")
        time = self.register_fields["time"].time().toString("HH:mm")
        fine = self.register_fields["fine"].text().strip()

        return {
            "vehicle": vehicle,
            "violation": violation,
            "location": location,
            "date": date,
            "time": time,
            "fine": fine
        }

    def clear_register_form(self):
        """Clear register form fields"""
        if hasattr(self, 'register_fields'):
            self.register_fields["vehicle"].clear()
            self.register_fields["violation"].setCurrentIndex(-1)
            self.register_fields["location"].clear()
            self.register_fields["fine"].clear()
            self.register_fields["date"].setDate(QDate.currentDate())
            self.register_fields["time"].setTime(QTime.currentTime())

    def build_view_page(self):
        """Build view violations page UI"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(20)
        layout.setContentsMargins(20, 20, 20, 20)

        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 20px;
            }
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(15, 15, 15, 15)
        card_layout.setSpacing(15)

        # Title and Search Container
        title_search_container = QWidget()
        title_search_container.setStyleSheet(
            f"background-color: {LIGHT}; border-top-left-radius: 20px; border-top-right-radius: 20px;")
        title_search_layout = QHBoxLayout(title_search_container)
        title_search_layout.setContentsMargins(0, 0, 0, 5)
        title_search_layout.setSpacing(0)

        # Left side: Title
        title_widget = QWidget()
        title_widget.setStyleSheet("background-color: transparent;")
        title_vbox = QVBoxLayout(title_widget)
        title_vbox.setContentsMargins(0, 0, 0, 0)
        title_vbox.setSpacing(2)

        title = QLabel("All Vehicle Violations")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #152238;")
        subtitle = QLabel("View, edit, and manage registered violations")
        subtitle.setStyleSheet("font-size: 13px; color: #6B7280; margin-bottom: 5px;")

        title_vbox.addWidget(title)
        title_vbox.addWidget(subtitle)

        # Right side: Search and Filter
        search_filter_widget = QWidget()
        search_filter_widget.setStyleSheet("background-color: transparent;")
        search_filter_layout = QHBoxLayout(search_filter_widget)
        search_filter_layout.setContentsMargins(0, 0, 0, 0)
        search_filter_layout.setSpacing(10)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search violations...")
        self.search_input.setMinimumWidth(200)
        self.search_input.setMaximumWidth(250)
        self.search_input.setStyleSheet(f"""
            QLineEdit {{
                background: {LIGHT};
                color: {DARK};
                border: 1px solid #cccccc;
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 14px;
            }}
            QLineEdit:focus {{
                border: 1px solid {DARK};
            }}
        """)

        self.status_filter = QComboBox()
        self.status_filter.addItems(["All Violations", "Pending", "Resolved"])
        self.status_filter.setCurrentIndex(0)
        self.status_filter.setMinimumWidth(150)
        self.status_filter.setMaximumWidth(180)
        self.status_filter.setStyleSheet(f"""
            QComboBox {{
                background: {LIGHT};
                color: {DARK};
                border: 1px solid #cccccc;
                border-radius: 8px;
                padding: 8px 12px;
                font-size: 14px;
            }}
            QComboBox::drop-down {{
                border: none;
                padding-right: 8px;
            }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px transparent;
                border-top: 5px solid {DARK};
            }}
            QComboBox QAbstractItemView {{
                background: {LIGHT};
                color: {DARK};
                border: 1px solid #cccccc;
                border-radius: 8px;
                selection-background-color: {DARK};
                selection-color: {LIGHT};
            }}
        """)

        search_filter_layout.addWidget(self.search_input)
        search_filter_layout.addWidget(self.status_filter)
        search_filter_layout.addStretch()

        title_search_layout.addWidget(title_widget)
        title_search_layout.addStretch()
        title_search_layout.addWidget(search_filter_widget)

        card_layout.addWidget(title_search_container)

        # Create scroll area for violations list
        self.violations_scroll = QScrollArea()
        self.violations_scroll.setWidgetResizable(True)
        self.violations_scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
        """)

        self.violations_container = QWidget()
        self.violations_container.setStyleSheet(f"background-color: {LIGHT};")
        self.violations_layout = QVBoxLayout(self.violations_container)
        self.violations_layout.setSpacing(0)
        self.violations_layout.setContentsMargins(0, 0, 0, 0)

        self.violations_scroll.setWidget(self.violations_container)
        card_layout.addWidget(self.violations_scroll, stretch=1)

        layout.addWidget(card, stretch=1)
        return page

    def clear_violations_list(self):
        """Clear violations list display"""
        while self.violations_layout.count():
            item = self.violations_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)

    # In View/admin_dashboard_view.py - Update load_violations_list method
    def load_violations_list(self, violations):
        """Load violations into the list view"""
        self.clear_violations_list()

        if not violations:
            # Empty state
            empty_container = self.create_empty_state("📄", "No violations recorded yet")
            self.violations_layout.addWidget(empty_container)
            return

        # Define column ratios for consistent spacing
        column_ratios = [2, 2, 3, 1, 1, 1, 1, 2]
        headers = ["Vehicle", "Violation", "Location", "Date", "Time", "Fine", "Status", "Actions"]

        # Create main container
        main_container = QWidget()
        main_container.setStyleSheet(f"background-color: {LIGHT};")
        main_layout = QVBoxLayout(main_container)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # ========== HEADER ROW ==========
        header_widget = QWidget()
        header_widget.setFixedHeight(40)
        header_widget.setStyleSheet(f"""
            background-color: {LIGHT};
            border-bottom: 2px solid #E5E7EB;
        """)
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(20, 0, 20, 0)
        header_layout.setSpacing(0)

        # Add header labels with stretch factors
        for i, header in enumerate(headers):
            label = QLabel(header)
            label.setStyleSheet(f"""
                color: {DARK};
                font-size: 12px;
                font-weight: bold;
                padding-left: 10px;
                padding-right: 10px;
            """)
            label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            header_layout.addWidget(label, stretch=column_ratios[i])

        main_layout.addWidget(header_widget)

        # Add separator
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("background-color: #E5E7EB;")
        separator.setFixedHeight(1)
        main_layout.addWidget(separator)

        # ========== SCROLLABLE ITEMS AREA ==========
        items_scroll = QScrollArea()
        items_scroll.setWidgetResizable(True)
        items_scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QScrollArea > QWidget > QWidget {
                background-color: transparent;
            }
        """)

        items_container = QWidget()
        items_container.setStyleSheet(f"background-color: {LIGHT};")
        items_layout = QVBoxLayout(items_container)
        items_layout.setSpacing(0)
        items_layout.setContentsMargins(0, 0, 0, 0)

        # Store violation items for controller access
        self.violation_items = []

        # Add violation items
        for i, data in enumerate(violations):
            violation_widget = self.create_violation_item(data, i, column_ratios)

            # ADD ACTION BUTTONS HERE
            self.add_violation_action_buttons(violation_widget, data)

            items_layout.addWidget(violation_widget)
            self.violation_items.append(violation_widget)

        items_layout.addStretch()
        items_scroll.setWidget(items_container)
        main_layout.addWidget(items_scroll, stretch=1)

        self.violations_layout.addWidget(main_container, stretch=1)

    # In View/admin_dashboard_view.py - Replace the create_violation_item method with this:
    def create_violation_item(self, data, row_index, column_ratios):
        """Create a single violation item row with fluid alignment"""
        widget = QWidget()
        widget.setFixedHeight(50)
        widget.setStyleSheet(f"""
            QWidget {{
                background-color: {LIGHT};
            }}
            QWidget:hover {{
                background-color: #F9FAFB;
            }}
        """)

        # Store data in widget for controller access
        widget.violation_data = data
        widget.row_index = row_index

        layout = QHBoxLayout(widget)
        layout.setContentsMargins(20, 5, 20, 5)
        layout.setSpacing(0)

        # 1. Vehicle
        vehicle_label = QLabel(data["vehicle_number"])
        vehicle_label.setStyleSheet(f"""
            color: {DARK};
            font-size: 12px;
            font-weight: 500;
            padding-left: 10px;
            padding-right: 10px;
        """)
        vehicle_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(vehicle_label, stretch=column_ratios[0])

        # 2. Violation
        violation_label = QLabel(data["violation_name"])
        violation_label.setStyleSheet(f"color: {DARK}; font-size: 12px; padding-left: 10px; padding-right: 10px;")
        violation_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(violation_label, stretch=column_ratios[1])

        # 3. Location
        location_label = QLabel(data["location"])
        location_label.setStyleSheet(f"color: {DARK}; font-size: 12px; padding-left: 10px; padding-right: 10px;")
        location_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(location_label, stretch=column_ratios[2])

        # 4. Date
        date_label = QLabel(data["violation_date"])
        date_label.setStyleSheet(f"color: {DARK}; font-size: 12px; padding-left: 10px; padding-right: 10px;")
        date_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(date_label, stretch=column_ratios[3])

        # 5. Time
        time_label = QLabel(data["violation_time"])
        time_label.setStyleSheet(f"color: {DARK}; font-size: 12px; padding-left: 10px; padding-right: 10px;")
        time_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(time_label, stretch=column_ratios[4])

        # 6. Fine
        fine_label = QLabel(f"${data['fine_amount']:.2f}")
        fine_label.setStyleSheet(f"color: {DARK}; font-size: 12px; padding-left: 10px; padding-right: 10px;")
        fine_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(fine_label, stretch=column_ratios[5])

        # 7. Status
        status_text = data.get("status_name", "pending")
        if status_text == "pending":
            status_style = "background-color: #f59e0b; color: white; border-radius: 4px; padding: 1px 3px; font-size: 12px; font-weight: bold;"
            status_display = "Pending"
        elif status_text == "resolved":
            status_style = "background-color: #07e03a; color: white; border-radius: 4px; padding: 1px 3px; font-size: 12px; font-weight: bold;"
            status_display = "Resolved"
        else:
            status_style = f"background-color: {DARK}; color: white; border-radius: 4px; padding: 4px 8px; font-size: 10px; font-weight: bold;"
            status_display = status_text.capitalize()

        status_container = QWidget()
        status_layout = QHBoxLayout(status_container)
        status_layout.setContentsMargins(10, 0, 10, 0)
        status_layout.setSpacing(0)

        status_label = QLabel(status_display)
        status_label.setStyleSheet(status_style)
        status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        status_label.setFixedSize(70, 24)
        status_layout.addWidget(status_label)
        status_layout.addStretch()

        layout.addWidget(status_container, stretch=column_ratios[6])

        # 8. Actions container (buttons will be added by controller)
        actions_container = QWidget()
        actions_container.setObjectName(f"actions_{row_index}")
        actions_layout = QHBoxLayout(actions_container)
        actions_layout.setContentsMargins(10, 0, 10, 0)
        actions_layout.setSpacing(4)

        # Store actions container for controller to add buttons
        widget.actions_container = actions_container

        layout.addWidget(actions_container, stretch=column_ratios[7])

        return widget

    # Add this method to View/admin_dashboard_view.py - Place it after create_violation_item method
    def add_violation_action_buttons(self, violation_widget, violation_data):
        """Add action buttons (Edit, Resolve, Print, Delete) to a violation item"""
        from PyQt6.QtGui import QIcon
        from PyQt6.QtCore import QSize

        actions_container = violation_widget.actions_container

        # Check if violation is already resolved
        status_text = violation_data.get("status_name", "pending")
        is_resolved = status_text == "resolved"

        # Edit button - FIXED ICON PATH
        edit_btn = QPushButton()
        edit_icon_path = self.get_icon_path("edit.png")
        if edit_icon_path:
            edit_btn.setIcon(QIcon(edit_icon_path))
        else:
            edit_btn.setText("✏️")
        edit_btn.setIconSize(QSize(14, 14))
        edit_btn.setToolTip("Edit violation")
        edit_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {LIGHT};
                color: {DARK};
                border: 1px solid {DARK};
                border-radius: 3px;
                padding: 4px;
                min-width: 30px;
                min-height: 30px;
            }}
            QPushButton:hover {{
                background-color: rgba(21, 34, 56, 0.1);
            }}
        """)

        # Resolve button - FIXED ICON PATH
        resolve_btn = QPushButton()
        resolve_icon_path = self.get_icon_path("resolve.png")
        if resolve_icon_path:
            resolve_btn.setIcon(QIcon(resolve_icon_path))
        else:
            resolve_btn.setText("✅")
        resolve_btn.setIconSize(QSize(14, 14))

        if is_resolved:
            resolve_btn.setToolTip("Already resolved")
            resolve_btn.setEnabled(False)
            resolve_btn.setStyleSheet("""
                QPushButton {
                    background-color: #E5E7EB;
                    color: #9CA3AF;
                    border: 1px solid #D1D5DB;
                    border-radius: 3px;
                    padding: 4px;
                    min-width: 30px;
                    min-height: 30px;
                }
            """)
        else:
            resolve_btn.setToolTip("Resolve violation")
            resolve_btn.setEnabled(True)
            resolve_btn.setStyleSheet("""
                QPushButton {
                    background-color: #FFFFFF;
                    color: #152238;
                    border: 1px solid #059669;
                    border-radius: 3px;
                    padding: 4px;
                    min-width: 30px;
                    min-height: 30px;
                }
                QPushButton:hover {
                    background-color: #D1FAE5;
                }
            """)

        # Print button - FIXED ICON PATH
        print_btn = QPushButton()
        print_icon_path = self.get_icon_path("print.png")
        if print_icon_path:
            print_btn.setIcon(QIcon(print_icon_path))
        else:
            print_btn.setText("🖨️")
        print_btn.setIconSize(QSize(14, 14))
        print_btn.setToolTip("Print violation ticket")
        print_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {LIGHT};
                color: {DARK};
                border: 1px solid {DARK};
                border-radius: 3px;
                padding: 4px;
                min-width: 30px;
                min-height: 30px;
            }}
            QPushButton:hover {{
                background-color: rgba(21, 34, 56, 0.1);
            }}
        """)

        # Delete button - FIXED ICON PATH
        delete_btn = QPushButton()
        delete_icon_path = self.get_icon_path("trashbin.png")
        if delete_icon_path:
            delete_btn.setIcon(QIcon(delete_icon_path))
        else:
            delete_btn.setText("🗑️")
        delete_btn.setIconSize(QSize(14, 14))
        delete_btn.setToolTip("Delete violation")
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: #FFFFFF;
                color: white;
                border: 1px solid #F42A2A;
                border-radius: 3px;
                padding: 4px;
                min-width: 30px;
                min-height: 30px;
            }
            QPushButton:hover {
                background-color: #f48383;
            }
        """)

        # Store buttons in widget for controller access
        violation_widget.edit_btn = edit_btn
        violation_widget.resolve_btn = resolve_btn
        violation_widget.print_btn = print_btn
        violation_widget.delete_btn = delete_btn

        # Add buttons to container
        actions_layout = actions_container.layout()
        actions_layout.addWidget(edit_btn)
        actions_layout.addWidget(resolve_btn)
        actions_layout.addWidget(print_btn)
        actions_layout.addWidget(delete_btn)
        actions_layout.addStretch()




    def create_empty_state(self, icon, message):
        """Create empty state UI"""
        empty_container = QWidget()
        empty_layout = QVBoxLayout(empty_container)
        empty_layout.setContentsMargins(0, 50, 0, 50)
        empty_layout.addStretch()

        empty_icon = QLabel(icon)
        empty_icon.setStyleSheet("font-size: 48px;")
        empty_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_layout.addWidget(empty_icon)

        empty_message = QLabel(message)
        empty_message.setStyleSheet(f"color: {DARK}; font-size: 14px; font-weight: 500;")
        empty_message.setAlignment(Qt.AlignmentFlag.AlignCenter)
        empty_layout.addWidget(empty_message)

        empty_layout.addStretch()
        return empty_container

    def build_user_management_page(self):
        """Build user management page UI"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 20px;
            }
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(15, 15, 15, 15)
        card_layout.setSpacing(15)

        # Title and Add Button Container
        title_button_container = QWidget()
        title_button_container.setStyleSheet(
            f"background-color: {LIGHT}; border-top-left-radius: 20px; border-top-right-radius: 20px;")
        title_button_layout = QHBoxLayout(title_button_container)
        title_button_layout.setContentsMargins(0, 0, 0, 5)

        # Left side: Title
        title_layout = QVBoxLayout()
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(2)

        title = QLabel("User Management")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #152238;")
        subtitle = QLabel("Manage staff accounts and permissions")
        subtitle.setStyleSheet("font-size: 13px; color: #6B7280; margin-bottom: 5px;")

        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)

        # Right side: Add User Button with icon - FIXED ICON PATH
        self.add_user_btn = QPushButton(" Add New Staff")
        self.add_user_btn.setMinimumHeight(40)
        self.add_user_btn.setFixedWidth(150)

        add_icon_path = self.get_icon_path("add.png")
        if add_icon_path:
            self.add_user_btn.setIcon(QIcon(add_icon_path))
            self.add_user_btn.setIconSize(QSize(16, 16))
        else:
            print("Note: add.png icon not found in View/icons folder")

        self.add_user_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {DARK};
                color: {LIGHT};
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
                padding: 8px 12px;
            }}
            QPushButton:hover {{
                background-color: #0f1a30;
            }}
            QPushButton::icon {{
                margin-right: 6px;
            }}
        """)

        # Add layouts to container
        title_button_layout.addLayout(title_layout)
        title_button_layout.addStretch()
        title_button_layout.addWidget(self.add_user_btn)

        card_layout.addWidget(title_button_container)

        # Create scroll area for users list
        self.users_scroll = QScrollArea()
        self.users_scroll.setWidgetResizable(True)
        self.users_scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
        """)

        self.users_container = QWidget()
        self.users_layout = QVBoxLayout(self.users_container)
        self.users_layout.setSpacing(0)
        self.users_layout.setContentsMargins(0, 0, 0, 0)

        self.users_scroll.setWidget(self.users_container)
        card_layout.addWidget(self.users_scroll, stretch=1)

        layout.addWidget(card, stretch=1)
        return page
    # In View/admin_dashboard_view.py - Update load_users_list method

    def load_users_list(self, users):
        """Load users into the list view with proper column alignment"""
        # Clear existing content
        while self.users_layout.count():
            item = self.users_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)

        if not users:
            # Empty state
            empty_container = QWidget()
            empty_layout = QVBoxLayout(empty_container)
            empty_layout.setContentsMargins(0, 50, 0, 50)
            empty_layout.addStretch()

            empty_icon = QLabel("👤")
            empty_icon.setStyleSheet("font-size: 48px;")
            empty_icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty_layout.addWidget(empty_icon)

            empty_message = QLabel("No users found")
            empty_message.setStyleSheet(f"color: {DARK}; font-size: 14px; font-weight: 500;")
            empty_message.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty_layout.addWidget(empty_message)

            empty_layout.addStretch()
            self.users_layout.addWidget(empty_container)
            return

        # Define column ratios for consistent spacing
        column_ratios = [2, 3, 1, 1, 2]  # Name, Email, Role, Status, Actions
        headers = ["Name", "Email", "Role", "Status", "Actions"]

        # Create main container
        main_container = QWidget()
        main_container.setStyleSheet(f"background-color: {LIGHT};")
        main_layout = QVBoxLayout(main_container)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # ========== HEADER ROW ==========
        header_widget = QWidget()
        header_widget.setFixedHeight(40)
        header_widget.setStyleSheet(f"""
            background-color: {LIGHT};
            border-bottom: 2px solid #E5E7EB;
        """)
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(15, 0, 15, 0)
        header_layout.setSpacing(0)

        # Add header labels with stretch factors
        for i, header in enumerate(headers):
            label = QLabel(header)
            label.setStyleSheet(f"""
                color: {DARK};
                font-size: 12px;
                font-weight: bold;
                padding-left: 10px;
                padding-right: 10px;
            """)
            label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            header_layout.addWidget(label, stretch=column_ratios[i])

        main_layout.addWidget(header_widget)

        # Add separator
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("background-color: #E5E7EB;")
        separator.setFixedHeight(1)
        main_layout.addWidget(separator)

        # ========== SCROLLABLE ITEMS AREA ==========
        items_scroll = QScrollArea()
        items_scroll.setWidgetResizable(True)
        items_scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QScrollArea > QWidget > QWidget {
                background-color: transparent;
            }
        """)

        items_container = QWidget()
        items_container.setStyleSheet(f"background-color: {LIGHT};")
        items_layout = QVBoxLayout(items_container)
        items_layout.setSpacing(0)
        items_layout.setContentsMargins(0, 0, 0, 0)

        # IMPORTANT: Initialize user_items list to store widgets
        self.user_items = []

        # Add user items
        for i, user in enumerate(users):
            user_widget = self.create_user_item(user, i, column_ratios)
            items_layout.addWidget(user_widget)
            self.user_items.append(user_widget)  # STORE THE WIDGET

        items_layout.addStretch()
        items_scroll.setWidget(items_container)
        main_layout.addWidget(items_scroll, stretch=1)

        self.users_layout.addWidget(main_container, stretch=1)
    # In View/admin_dashboard_view.py - Update the create_user_item method
    def create_user_item(self, user, row_index, column_ratios):
        """Create a single user item row with proper column alignment"""
        widget = QWidget()
        widget.setFixedHeight(50)
        widget.setStyleSheet(f"""
            QWidget {{
                background-color: {LIGHT};
            }}
            QWidget:hover {{
                background-color: #F9FAFB;
            }}
        """)

        # Store data in widget for controller access
        widget.user_data = user
        widget.row_index = row_index

        layout = QHBoxLayout(widget)
        layout.setContentsMargins(15, 5, 15, 5)
        layout.setSpacing(0)

        # 1. Name
        name_label = QLabel(user["name"])
        name_label.setStyleSheet(f"""
            color: {DARK};
            font-size: 12px;
            font-weight: 500;
            padding-left: 10px;
            padding-right: 10px;
        """)
        name_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(name_label, stretch=column_ratios[0])

        # 2. Email
        email_label = QLabel(user["email"])
        email_label.setStyleSheet(f"""
            color: {DARK};
            font-size: 12px;
            padding-left: 10px;
            padding-right: 10px;
        """)
        email_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(email_label, stretch=column_ratios[1])

        # 3. Role
        role_label = QLabel(user["role"])
        role_label.setStyleSheet(f"""
            color: {DARK};
            font-size: 12px;
            padding-left: 10px;
            padding-right: 10px;
        """)
        role_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(role_label, stretch=column_ratios[2])

        # 4. Status
        status_text = user["status_name"]
        if status_text == "active":
            status_style = """
                color: #059669;
                font-weight: bold;
                padding-left: 10px;
                padding-right: 10px;
            """
            status_display = "Active"
        else:
            status_style = """
                color: #dc2626;
                font-weight: bold;
                padding-left: 10px;
                padding-right: 10px;
            """
            status_display = "Inactive"

        status_label = QLabel(status_display)
        status_label.setStyleSheet(status_style)
        status_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        layout.addWidget(status_label, stretch=column_ratios[3])

        # 5. Actions - CREATE THE ACTUAL BUTTONS HERE
        actions_container = QWidget()
        actions_layout = QHBoxLayout(actions_container)
        actions_layout.setContentsMargins(10, 0, 10, 0)
        actions_layout.setSpacing(6)

        # Edit button - FIXED ICON PATH
        edit_btn = QPushButton()
        edit_icon_path = self.get_icon_path("edit.png")
        if edit_icon_path:
            edit_btn.setIcon(QIcon(edit_icon_path))
            edit_btn.setIconSize(QSize(14, 14))
        else:
            edit_btn.setText("✏️")
        edit_btn.setToolTip("Edit user")
        edit_btn.setFixedSize(30, 30)
        edit_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {LIGHT};
                color: {DARK};
                border: 1px solid {DARK};
                border-radius: 3px;
                padding: 4px;
            }}
            QPushButton:hover {{
                background-color: rgba(21, 34, 56, 0.1);
            }}
        """)

        # Status toggle button
        if user["status_name"] == "active":
            toggle_btn = QPushButton("Deactivate")
            toggle_btn.setFixedSize(85, 25)
            toggle_btn.setStyleSheet("""
                QPushButton {
                    background-color: #dc2626;
                    color: white;
                    border: 1px solid #dc2626;
                    border-radius: 3px;
                    font-size: 10px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #b91c1c;
                }
            """)
        else:
            toggle_btn = QPushButton("Activate")
            toggle_btn.setFixedSize(85, 25)
            toggle_btn.setStyleSheet("""
                QPushButton {
                    background-color: #059669;
                    color: white;
                    border: 1px solid #059669;
                    border-radius: 3px;
                    font-size: 10px;
                    font-weight: bold;
                }
                QPushButton:hover {
                    background-color: #047857;
                }
            """)

        # Delete button - FIXED ICON PATH
        delete_btn = QPushButton()
        delete_icon_path = self.get_icon_path("trashbin.png")
        if delete_icon_path:
            delete_btn.setIcon(QIcon(delete_icon_path))
            delete_btn.setIconSize(QSize(14, 14))
        else:
            delete_btn.setText("🗑️")
        delete_btn.setToolTip("Delete user")
        delete_btn.setFixedSize(30, 30)
        delete_btn.setStyleSheet("""
            QPushButton {
                background-color: white;
                color: white;
                border: 1px solid #F42A2A;
                border-radius: 3px;
                padding: 4px;
            }
            QPushButton:hover {
                background-color: #f48383;
            }
        """)

        # Store buttons in widget for controller access
        widget.edit_btn = edit_btn
        widget.toggle_btn = toggle_btn
        widget.delete_btn = delete_btn
        widget.actions_container = actions_container

        # Add buttons to layout
        actions_layout.addWidget(edit_btn)
        actions_layout.addWidget(toggle_btn)
        actions_layout.addWidget(delete_btn)
        actions_layout.addStretch()

        layout.addWidget(actions_container, stretch=column_ratios[4])

        return widget

    def build_staff_logs_page(self):
        """Build staff activity logs page UI"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        card = QFrame()
        card.setStyleSheet("""
            QFrame {
                background-color: #FFFFFF;
                border-radius: 20px;
            }
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(15, 15, 15, 15)
        card_layout.setSpacing(15)

        title_container = QWidget()
        title_container.setStyleSheet(
            f"background-color: {LIGHT}; border-top-left-radius: 20px; border-top-right-radius: 20px;")
        title_layout = QVBoxLayout(title_container)
        title_layout.setContentsMargins(0, 0, 0, 5)

        title = QLabel("Staff Activity Logs")
        title.setStyleSheet("font-size: 18px; font-weight: bold; color: #152238;")
        subtitle = QLabel("Track all staff activities and changes")
        subtitle.setStyleSheet("font-size: 13px; color: #6B7280; margin-bottom: 5px;")
        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)
        card_layout.addWidget(title_container)

        # Create scroll area for logs list
        self.logs_scroll = QScrollArea()
        self.logs_scroll.setWidgetResizable(True)
        self.logs_scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
        """)

        self.logs_container = QWidget()
        self.logs_layout = QVBoxLayout(self.logs_container)
        self.logs_layout.setSpacing(0)
        self.logs_layout.setContentsMargins(0, 0, 0, 0)

        self.logs_scroll.setWidget(self.logs_container)
        card_layout.addWidget(self.logs_scroll, stretch=1)

        layout.addWidget(card, stretch=1)
        return page

    def load_logs_list(self, activity_logs):
        """Load activity logs into the list view"""
        # Clear existing content
        while self.logs_layout.count():
            item = self.logs_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)

        if not activity_logs:
            empty_container = self.create_empty_state("📋", "No activity logs yet")
            self.logs_layout.addWidget(empty_container)
            return

        # Create header row with FIXED widths
        header_widget = QWidget()
        header_widget.setFixedHeight(40)
        header_widget.setStyleSheet(f"""
            background-color: {LIGHT};
            border-bottom: 2px solid #E5E7EB;
        """)
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(15, 0, 15, 0)
        header_layout.setSpacing(0)

        # Define column widths
        column_widths = [150, 150, 300, 150]

        headers = ["Staff", "Action", "Details", "Timestamp"]
        for i, header in enumerate(headers):
            label = QLabel(header)
            label.setFixedWidth(column_widths[i])
            label.setStyleSheet(f"""
                color: {DARK};
                font-size: 12px;
                font-weight: bold;
                padding-left: 5px;
            """)
            label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
            header_layout.addWidget(label)

        self.logs_layout.addWidget(header_widget)

        # Add separator
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("background-color: #E5E7EB;")
        separator.setFixedHeight(1)
        self.logs_layout.addWidget(separator)

        # Create container for all log items
        items_container = QWidget()
        items_layout = QVBoxLayout(items_container)
        items_layout.setSpacing(0)
        items_layout.setContentsMargins(0, 0, 0, 0)

        # Store log items for controller access
        self.log_items = []

        # Add log items
        for i, log in enumerate(activity_logs):
            log_widget = self.create_log_item(log, column_widths)
            items_layout.addWidget(log_widget)
            self.log_items.append(log_widget)

        items_layout.addStretch()
        self.logs_layout.addWidget(items_container)

    def create_log_item(self, log, column_widths):
        """Create a single log item"""
        widget = QWidget()
        widget.setFixedHeight(50)
        widget.setStyleSheet(f"""
            QWidget {{
                background-color: {LIGHT};
            }}
            QWidget:hover {{
                background-color: #F9FAFB;
            }}
        """)

        layout = QHBoxLayout(widget)
        layout.setContentsMargins(15, 5, 15, 5)
        layout.setSpacing(0)

        # 1. STAFF COLUMN
        staff_container = QWidget()
        staff_container.setFixedWidth(column_widths[0])
        staff_layout = QHBoxLayout(staff_container)
        staff_layout.setContentsMargins(5, 0, 0, 0)
        staff_layout.setSpacing(0)

        staff_label = QLabel(log["user_name"])
        staff_label.setStyleSheet(f"""
            color: {DARK};
            font-size: 12px;
            font-weight: 500;
        """)
        staff_label.setWordWrap(True)
        staff_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        staff_layout.addWidget(staff_label)
        staff_layout.addStretch()
        layout.addWidget(staff_container)

        # 2. ACTION COLUMN
        action_container = QWidget()
        action_container.setFixedWidth(column_widths[1])
        action_layout = QHBoxLayout(action_container)
        action_layout.setContentsMargins(5, 0, 0, 0)

        action_text = log["action"]
        color = ACTION_COLORS.get(action_text, "#6B7280")

        badge = QLabel(action_text)
        badge.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        badge.setFixedHeight(22)
        badge.setStyleSheet(f"""
            QLabel {{
                color: white;
                background-color: {color};
                border-radius: 11px;
                padding: 2px 10px;
                font-size: 11px;
                font-weight: 600;
            }}
        """)
        action_layout.addWidget(badge)
        action_layout.addStretch()
        layout.addWidget(action_container)

        # 3. DETAILS COLUMN
        details_container = QWidget()
        details_container.setFixedWidth(column_widths[2])
        details_layout = QHBoxLayout(details_container)
        details_layout.setContentsMargins(5, 0, 0, 0)

        details_label = QLabel(log.get("details", ""))
        details_label.setStyleSheet(f"""
            color: #2563EB;
            font-size: 12px;
            font-weight: 500;
        """)
        details_label.setWordWrap(True)
        details_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        details_layout.addWidget(details_label)
        details_layout.addStretch()
        layout.addWidget(details_container)

        # 4. TIMESTAMP COLUMN
        timestamp_container = QWidget()
        timestamp_container.setFixedWidth(column_widths[3])
        timestamp_layout = QHBoxLayout(timestamp_container)
        timestamp_layout.setContentsMargins(5, 0, 0, 0)

        timestamp_label = QLabel(log["timestamp"])
        timestamp_label.setStyleSheet(f"""
            color: #6B7280;
            font-size: 11px;
        """)
        timestamp_label.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter)
        timestamp_layout.addWidget(timestamp_label)
        timestamp_layout.addStretch()
        layout.addWidget(timestamp_container)

        return widget

    def build_account_page(self, current_user):
        """Build account management page UI"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        card = QFrame()
        card.setStyleSheet(f"""
            QFrame {{
                background-color: {LIGHT};
                border-radius: 20px;
                border: 1px solid #E5E7EB;
            }}
        """)
        card_layout = QVBoxLayout(card)
        card_layout.setContentsMargins(30, 25, 30, 25)
        card_layout.setSpacing(20)

        # Title Section
        title_section = QWidget()
        title_section.setStyleSheet("background-color: transparent;")
        title_layout = QVBoxLayout(title_section)
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(5)

        title = QLabel("Account Management")
        title.setStyleSheet(f"font-size: 24px; font-weight: bold; color: {DARK}; border: none;")

        subtitle = QLabel("Update your personal information and password")
        subtitle.setStyleSheet("font-size: 14px; color: #6B7280; border: none;")

        title_layout.addWidget(title)
        title_layout.addWidget(subtitle)
        card_layout.addWidget(title_section)

        # Separator
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("background-color: #E5E7EB;")
        separator.setFixedHeight(1)
        card_layout.addWidget(separator)

        # Form Section
        form_section = QWidget()
        form_section.setStyleSheet("background-color: transparent;")
        form_layout = QVBoxLayout(form_section)
        form_layout.setContentsMargins(0, 0, 0, 0)
        form_layout.setSpacing(20)

        # Name Field
        name_container = QWidget()
        name_container.setStyleSheet("background-color: transparent;")
        name_vbox = QVBoxLayout(name_container)
        name_vbox.setContentsMargins(0, 0, 0, 0)
        name_vbox.setSpacing(8)

        name_label = QLabel("Full Name:")
        name_label.setStyleSheet(f"color: {DARK}; font-size: 14px; font-weight: bold; border: none;")
        self.name_input = QLineEdit(current_user.get("name", ""))
        self.name_input.setPlaceholderText("Enter your full name")
        self.name_input.setStyleSheet(f"""
            QLineEdit {{
                padding: 12px 15px;
                border-radius: 8px;
                border: 1px solid #D1D5DB;
                background-color: white;
                color: {DARK};
                font-size: 14px;
            }}
            QLineEdit:focus {{
                border: 1px solid {DARK};
            }}
        """)

        name_vbox.addWidget(name_label)
        name_vbox.addWidget(self.name_input)
        form_layout.addWidget(name_container)

        # Username Field (Read-only)
        username_container = QWidget()
        username_container.setStyleSheet("background-color: transparent;")
        username_vbox = QVBoxLayout(username_container)
        username_vbox.setContentsMargins(0, 0, 0, 0)
        username_vbox.setSpacing(8)

        username_label = QLabel("Username:")
        username_label.setStyleSheet(f"color: {DARK}; font-size: 14px; font-weight: bold; border: none;")

        username_display = QWidget()
        username_display.setStyleSheet(f"""
            background-color: #F3F4F6;
            border-radius: 8px;
            padding: 12px 15px;
        """)
        username_display_layout = QHBoxLayout(username_display)
        username_display_layout.setContentsMargins(0, 0, 0, 0)

        username_value = QLabel(current_user.get("username", ""))
        username_value.setStyleSheet(f"color: {DARK}; font-size: 14px; font-weight: 500;")
        username_display_layout.addWidget(username_value)

        username_vbox.addWidget(username_label)
        username_vbox.addWidget(username_display)
        form_layout.addWidget(username_container)

        # Password Section
        password_section = QWidget()
        password_section.setStyleSheet("background-color: transparent;")
        password_vbox = QVBoxLayout(password_section)
        password_vbox.setContentsMargins(0, 0, 0, 0)
        password_vbox.setSpacing(8)

        password_title = QLabel("Change Password")
        password_title.setStyleSheet(
            f"color: {DARK}; font-size: 16px; font-weight: bold; margin-top: 10px; border: none;")
        password_vbox.addWidget(password_title)

        # New Password
        new_pass_container = QWidget()
        new_pass_container.setStyleSheet("background-color: transparent;")
        new_pass_vbox = QVBoxLayout(new_pass_container)
        new_pass_vbox.setContentsMargins(0, 0, 0, 0)
        new_pass_vbox.setSpacing(8)

        new_pass_label = QLabel("New Password:")
        new_pass_label.setStyleSheet(f"color: {DARK}; font-size: 14px; font-weight: 500; border: none")

        self.new_pass_input = QLineEdit()
        self.new_pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.new_pass_input.setPlaceholderText("Enter new password")
        self.new_pass_input.setStyleSheet(f"""
            QLineEdit {{
                padding: 12px 15px;
                border-radius: 8px;
                border: 1px solid #D1D5DB;
                background-color: white;
                color: {DARK};
                font-size: 14px;
            }}
            QLineEdit:focus {{
                border: 1px solid {DARK};
            }}
        """)

        new_pass_vbox.addWidget(new_pass_label)
        new_pass_vbox.addWidget(self.new_pass_input)
        password_vbox.addWidget(new_pass_container)

        # Confirm Password
        confirm_pass_container = QWidget()
        confirm_pass_container.setStyleSheet("background-color: transparent;")
        confirm_pass_vbox = QVBoxLayout(confirm_pass_container)
        confirm_pass_vbox.setContentsMargins(0, 0, 0, 0)
        confirm_pass_vbox.setSpacing(8)

        confirm_pass_label = QLabel("Confirm New Password:")
        confirm_pass_label.setStyleSheet(f"color: {DARK}; font-size: 14px; font-weight: 500; border: none")

        self.confirm_pass_input = QLineEdit()
        self.confirm_pass_input.setEchoMode(QLineEdit.EchoMode.Password)
        self.confirm_pass_input.setPlaceholderText("Confirm new password")
        self.confirm_pass_input.setStyleSheet(f"""
            QLineEdit {{
                padding: 12px 15px;
                border-radius: 8px;
                border: 1px solid #D1D5DB;
                background-color: white;
                color: {DARK};
                font-size: 14px;
            }}
            QLineEdit:focus {{
                border: 1px solid {DARK};
            }}
        """)

        confirm_pass_vbox.addWidget(confirm_pass_label)
        confirm_pass_vbox.addWidget(self.confirm_pass_input)
        password_vbox.addWidget(confirm_pass_container)

        form_layout.addWidget(password_section)
        card_layout.addWidget(form_section)

        # Buttons container (buttons will be added by controller)
        self.account_buttons_container = QWidget()
        self.account_buttons_container.setStyleSheet("background-color: transparent;")
        self.account_buttons_layout = QHBoxLayout(self.account_buttons_container)
        self.account_buttons_layout.setContentsMargins(0, 20, 0, 10)
        self.account_buttons_layout.setSpacing(15)

        card_layout.addWidget(self.account_buttons_container)

        layout.addWidget(card)
        layout.addStretch()
        return page

    def get_account_form_data(self):
        """Get data from account form"""
        return {
            "name": self.name_input.text().strip(),
            "new_password": self.new_pass_input.text().strip(),
            "confirm_password": self.confirm_pass_input.text().strip()
        }

    def clear_account_password_fields(self):
        """Clear password fields in account form"""
        self.new_pass_input.clear()
        self.confirm_pass_input.clear()

    # ========= DIALOG VIEW METHODS =========

    def create_edit_violation_dialog(self, violation_data):
        """Create edit violation dialog UI"""
        dlg = QDialog(self)
        dlg.setWindowTitle("Edit Violation")
        dlg.setFixedSize(550, 500)

        layout = QVBoxLayout(dlg)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        # Title
        title_label = QLabel("Edit Violation")
        title_label.setStyleSheet(f"""
            font-size: 22px;
            font-weight: bold;
            color: {DARK};
            margin-bottom: 5px;
        """)
        layout.addWidget(title_label)

        # Create a scroll area for the form
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
        """)

        scroll_widget = QWidget()
        scroll_layout = QVBoxLayout(scroll_widget)
        scroll_layout.setContentsMargins(0, 0, 0, 0)

        # Form layout
        form = QFormLayout()
        form.setSpacing(18)
        form.setLabelAlignment(Qt.AlignmentFlag.AlignRight)

        # Vehicle
        vehicle_input = QLineEdit(violation_data["vehicle_number"])
        vehicle_input.setMinimumHeight(45)

        # Violation - Use QComboBox
        violation_input = QComboBox()
        violation_input.addItems([
            "Reckless Driving",
            "D.U.I",
            "Speeding",
            "No Seatbelt",
            "Running Red Lights",
            "Illegal Parking",
            "Others"
        ])
        violation_input.setCurrentText(violation_data["violation_name"])
        violation_input.setMinimumHeight(45)

        # Location
        location_input = QLineEdit(violation_data["location"])
        location_input.setMinimumHeight(45)

        # Date
        date_input = QLineEdit(violation_data["violation_date"])
        date_input.setMinimumHeight(45)

        # Time
        time_input = QLineEdit(violation_data["violation_time"])
        time_input.setMinimumHeight(45)

        # Fine
        fine_input = QLineEdit(str(violation_data["fine_amount"]))
        fine_input.setMinimumHeight(45)

        # Status
        status_combo = QComboBox()
        status_combo.addItems(["Pending", "Resolved"])
        current_status = violation_data.get("status_name", "pending")
        status_combo.setCurrentText("Resolved" if current_status == "resolved" else "Pending")
        status_combo.setMinimumHeight(45)

        # Style all input fields
        for widget in [vehicle_input, location_input, date_input, time_input, fine_input]:
            widget.setStyleSheet(f"""
                QLineEdit {{
                    background: {LIGHT};
                    color: {DARK};
                    border: 1px solid #cccccc;
                    border-radius: 8px;
                    padding: 12px 15px;
                    font-size: 15px;
                    min-height: 45px;
                }}
                QLineEdit:focus {{
                    border: 1px solid {DARK};
                }}
            """)

        # Style the combo boxes
        for combo in [violation_input, status_combo]:
            combo.setStyleSheet(f"""
                QComboBox {{
                    background: {LIGHT};
                    color: {DARK};
                    border: 1px solid #cccccc;
                    border-radius: 8px;
                    padding: 12px 15px;
                    font-size: 15px;
                    min-height: 45px;
                }}
                QComboBox::drop-down {{
                    border: none;
                    padding-right: 15px;
                }}
                QComboBox::down-arrow {{
                    image: none;
                    border-left: 6px solid transparent;
                    border-right: 6px solid transparent;
                    border-top: 6px solid {DARK};
                }}
                QComboBox QAbstractItemView {{
                    background: {LIGHT};
                    color: {DARK};
                    border: 1px solid #cccccc;
                    border-radius: 8px;
                    padding: 10px;
                    selection-background-color: {DARK};
                    selection-color: {LIGHT};
                    font-size: 14px;
                }}
            """)

        # Add rows to form with styled labels
        form.addRow(self.create_form_label("Vehicle:"), vehicle_input)
        form.addRow(self.create_form_label("Violation:"), violation_input)
        form.addRow(self.create_form_label("Location:"), location_input)
        form.addRow(self.create_form_label("Date:"), date_input)
        form.addRow(self.create_form_label("Time:"), time_input)
        form.addRow(self.create_form_label("Fine:"), fine_input)
        form.addRow(self.create_form_label("Status:"), status_combo)

        scroll_layout.addLayout(form)
        scroll_layout.addStretch()
        scroll.setWidget(scroll_widget)

        layout.addWidget(scroll)

        # Store dialog and inputs for controller access
        dlg.inputs = {
            "vehicle": vehicle_input,
            "violation": violation_input,
            "location": location_input,
            "date": date_input,
            "time": time_input,
            "fine": fine_input,
            "status": status_combo
        }

        # Buttons will be added by controller
        dlg.button_layout = QHBoxLayout()
        dlg.button_layout.setSpacing(20)
        layout.addLayout(dlg.button_layout)

        return dlg

    def create_form_label(self, text):
        """Helper function to create styled form labels"""
        label = QLabel(text)
        label.setStyleSheet(f"""
            color: {DARK};
            font-weight: bold;
            font-size: 15px;
            padding-right: 15px;
        """)
        return label

    def create_add_user_dialog(self):
        """Create add user dialog UI"""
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

        # Username
        username_input = QLineEdit()
        username_input.setPlaceholderText("Enter username")

        # Email
        email_input = QLineEdit()
        email_input.setPlaceholderText("Enter email address")

        # Password
        password_input = QLineEdit()
        password_input.setPlaceholderText("Enter password")
        password_input.setEchoMode(QLineEdit.EchoMode.Password)

        # Confirm Password
        confirm_password_input = QLineEdit()
        confirm_password_input.setPlaceholderText("Confirm password")
        confirm_password_input.setEchoMode(QLineEdit.EchoMode.Password)

        # Role
        role_combo = QComboBox()
        role_combo.addItems(["staff"])

        # Style all inputs
        for widget in [name_input, username_input, email_input, password_input, confirm_password_input]:
            widget.setStyleSheet(f"""
                QLineEdit {{
                    background: {LIGHT};
                    color: {DARK};
                    border: 1px solid #cccccc;
                    border-radius: 8px;
                    padding: 10px;
                    font-size: 14px;
                }}
            """)

        role_combo.setStyleSheet(f"""
            QComboBox {{
                background: {LIGHT};
                color: {DARK};
                border: 1px solid #cccccc;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
            }}
        """)

        form.addRow(self.create_form_label("Full Name:"), name_input)
        form.addRow(self.create_form_label("Username:"), username_input)
        form.addRow(self.create_form_label("Email:"), email_input)
        form.addRow(self.create_form_label("Password:"), password_input)
        form.addRow(self.create_form_label("Confirm Password:"), confirm_password_input)
        form.addRow(self.create_form_label("Role:"), role_combo)

        layout.addLayout(form)
        layout.addSpacing(20)

        # Store dialog and inputs for controller access
        dlg.inputs = {
            "name": name_input,
            "username": username_input,
            "email": email_input,
            "password": password_input,
            "confirm_password": confirm_password_input,
            "role": role_combo
        }

        # Buttons will be added by controller
        dlg.button_layout = QHBoxLayout()
        layout.addLayout(dlg.button_layout)

        return dlg

    def create_edit_user_dialog(self, user_data):
        """Create edit user dialog UI"""
        dlg = QDialog(self)
        dlg.setWindowTitle("Edit User")
        dlg.setFixedSize(400, 300)

        layout = QVBoxLayout(dlg)

        form = QFormLayout()

        name_input = QLineEdit(user_data["name"])
        email_input = QLineEdit(user_data["email"])
        role_input = QComboBox()
        role_input.addItems(["staff"])
        role_input.setCurrentText(user_data["role"].lower())

        for widget in [name_input, email_input]:
            widget.setStyleSheet(f"""
                background: {LIGHT};
                color: {DARK};
                border: 1px solid #cccccc;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
            """)

        role_input.setStyleSheet(f"""
            QComboBox {{
                background: {LIGHT};
                color: {DARK};
                border: 1px solid #cccccc;
                border-radius: 8px;
                padding: 10px;
                font-size: 14px;
            }}
        """)

        form.addRow(self.create_form_label("Name:"), name_input)
        form.addRow(self.create_form_label("Email:"), email_input)
        form.addRow(self.create_form_label("Role:"), role_input)

        layout.addLayout(form)
        layout.addSpacing(20)

        # Store dialog and inputs for controller access
        dlg.inputs = {
            "name": name_input,
            "email": email_input,
            "role": role_input
        }

        # Button will be added by controller
        dlg.button_layout = QHBoxLayout()
        layout.addLayout(dlg.button_layout)

        return dlg

    def create_confirmation_dialog(self, title, message, informative_text=""):
        """Create confirmation dialog UI"""
        confirm = QMessageBox(self)
        confirm.setIcon(QMessageBox.Icon.Question)
        confirm.setWindowTitle(title)
        confirm.setText(message)
        if informative_text:
            confirm.setInformativeText(informative_text)

        confirm.setStyleSheet(f"""
            QMessageBox {{
                background-color: {PRIMARY};
                color: {DARK};
                font-size: 14px;
            }}
            QMessageBox QLabel {{
                color: {DARK};
                font-size: 14px;
            }}
            QMessageBox QPushButton {{
                background-color: {DARK};
                color: {LIGHT};
                border: 1px solid {DARK};
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 14px;
                font-weight: bold;
                min-width: 80px;
            }}
            QMessageBox QPushButton:hover {{
                background-color: #0f1a30;
            }}
        """)

        return confirm

    def create_message_dialog(self, title, message, icon=QMessageBox.Icon.Information):
        """Create message dialog UI"""
        msg = QMessageBox(self)
        msg.setIcon(icon)
        msg.setWindowTitle(title)
        msg.setText(message)

        msg.setStyleSheet(f"""
            QMessageBox {{
                background-color: {PRIMARY};
                color: {DARK};
                font-size: 14px;
            }}
            QMessageBox QLabel {{
                color: {DARK};
                font-size: 14px;
            }}
            QMessageBox QPushButton {{
                background-color: {DARK};
                color: {LIGHT};
                border: 1px solid {DARK};
                border-radius: 6px;
                padding: 8px 16px;
                font-size: 14px;
                font-weight: bold;
                min-width: 80px;
            }}
            QMessageBox QPushButton:hover {{
                background-color: #0f1a30;
            }}
        """)

        return msg

    # Add these methods to your AdminDashboardView class

    def create_export_dialog(self, violations_data=None):
        """Create export options dialog"""
        dlg = QDialog(self)
        dlg.setWindowTitle("Export Violations Report")
        dlg.setFixedSize(500, 550)

        # Store violations data as dialog property
        dlg.violations_data = violations_data

        # Set dialog background
        dlg.setStyleSheet(f"""
            QDialog {{
                background-color: {PRIMARY};
            }}
        """)

        layout = QVBoxLayout(dlg)
        layout.setContentsMargins(25, 25, 25, 25)
        layout.setSpacing(20)

        # Title
        title = QLabel("Export Violations Report")
        title.setStyleSheet(f"""
            font-size: 20px;
            font-weight: bold;
            color: {DARK};
            margin-bottom: 5px;
        """)
        layout.addWidget(title)

        # ========== TIME PERIOD SELECTION ==========
        period_group = QGroupBox("Time Period")
        period_group.setMinimumHeight(180)
        period_group.setStyleSheet(f"""
            QGroupBox {{
                color: {DARK};
                font-weight: bold;
                font-size: 14px;
                border: 2px solid {DARK};
                border-radius: 10px;
                padding-top: 15px;
                background-color: {PRIMARY};
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 10px 0 10px;
                color: {DARK};
            }}
        """)

        period_layout = QVBoxLayout(period_group)
        period_layout.setSpacing(8)
        period_layout.setContentsMargins(15, 10, 15, 15)

        # Create button group for radio buttons
        period_button_group = QButtonGroup()

        # Period options
        periods = [
            ("Last Week", "week"),
            ("Last Month", "month"),
            ("Last 3 Months", "3months"),
            ("Last 6 Months", "6months"),
            ("Last Year", "year"),
            ("Custom Range", "custom"),
            ("All Time", "all")
        ]

        # Store radio buttons for access
        radio_buttons = {}
        custom_radio = None

        for text, value in periods:
            radio = QRadioButton(text)
            radio.setStyleSheet(f"""
                QRadioButton {{
                    color: {DARK};
                    font-size: 14px;
                    font-weight: 500;
                    background-color: transparent;
                    spacing: 8px;
                }}
                QRadioButton::indicator {{
                    width: 18px;
                    height: 18px;
                }}
                QRadioButton::indicator:unchecked {{
                    border: 2px solid #9CA3AF;
                    border-radius: 9px;
                    background-color: {LIGHT};
                }}
                QRadioButton::indicator:checked {{
                    border: 2px solid {DARK};
                    border-radius: 9px;
                    background-color: {DARK};
                }}
                QRadioButton:hover {{
                    color: #0f1a30;
                }}
            """)

            # Set "All Time" as default
            if value == "all":
                radio.setChecked(True)

            if value == "custom":
                custom_radio = radio

            period_layout.addWidget(radio)
            period_button_group.addButton(radio)
            radio_buttons[radio] = value

        period_layout.addStretch()
        layout.addWidget(period_group)

        # ========== CUSTOM DATE RANGE (HIDDEN BY DEFAULT) ==========
        custom_range_container = QWidget()
        custom_range_container.setVisible(False)
        custom_range_container.setStyleSheet(f"""
            background-color: {LIGHT};
            border-radius: 8px;
            padding: 15px;
            border: 1px solid #D1D5DB;
        """)

        custom_layout = QVBoxLayout(custom_range_container)
        custom_layout.setSpacing(12)

        date_range_label = QLabel("Select Date Range:")
        date_range_label.setStyleSheet(f"""
            color: {DARK};
            font-size: 14px;
            font-weight: 600;
            padding-bottom: 5px;
        """)
        custom_layout.addWidget(date_range_label)

        date_range_layout = QHBoxLayout()
        date_range_layout.setSpacing(10)

        export_start_date = QDateEdit()
        export_start_date.setDate(QDate.currentDate().addMonths(-1))
        export_start_date.setDisplayFormat("dd/MM/yyyy")
        export_start_date.setCalendarPopup(True)
        export_start_date.setMinimumHeight(35)
        export_start_date.setStyleSheet(f"""
            QDateEdit {{
                background-color: {LIGHT};
                color: {DARK};
                border: 1px solid #D1D5DB;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 13px;
                font-weight: 500;
                min-width: 120px;
            }}
            QDateEdit::drop-down {{
                width: 20px;
                border-left: 1px solid #D1D5DB;
            }}
            QDateEdit::down-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid {DARK};
            }}
        """)

        export_end_date = QDateEdit()
        export_end_date.setDate(QDate.currentDate())
        export_end_date.setDisplayFormat("dd/MM/yyyy")
        export_end_date.setCalendarPopup(True)
        export_end_date.setMinimumHeight(35)
        export_end_date.setStyleSheet(f"""
            QDateEdit {{
                background-color: {LIGHT};
                color: {DARK};
                border: 1px solid #D1D5DB;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 13px;
                font-weight: 500;
                min-width: 120px;
            }}
            QDateEdit::drop-down {{
                width: 20px;
                border-left: 1px solid #D1D5DB;
            }}
            QDateEdit::down-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid {DARK};
            }}
        """)

        to_label = QLabel("to")
        to_label.setStyleSheet(f"""
            color: {DARK};
            font-weight: 600;
            font-size: 14px;
            padding: 0 5px;
        """)

        date_range_layout.addWidget(export_start_date)
        date_range_layout.addWidget(to_label)
        date_range_layout.addWidget(export_end_date)
        date_range_layout.addStretch()

        custom_layout.addLayout(date_range_layout)
        layout.addWidget(custom_range_container)

        # ========== EXPORT OPTIONS ==========
        options_group = QGroupBox("Export Options")
        options_group.setMinimumHeight(140)
        options_group.setStyleSheet(f"""
            QGroupBox {{
                color: {DARK};
                font-weight: bold;
                font-size: 14px;
                border: 2px solid {DARK};
                border-radius: 10px;
                padding-top: 15px;
                background-color: {PRIMARY};
            }}
            QGroupBox::title {{
                subcontrol-origin: margin;
                left: 15px;
                padding: 0 10px 0 10px;
                color: {DARK};
            }}
        """)

        options_layout = QVBoxLayout(options_group)
        options_layout.setSpacing(12)
        options_layout.setContentsMargins(15, 10, 15, 15)

        include_chart_check = QCheckBox("Include Pie Chart")
        include_chart_check.setChecked(True)
        include_chart_check.setStyleSheet(f"""
            QCheckBox {{
                color: {DARK};
                font-size: 14px;
                font-weight: 500;
                background-color: transparent;
                spacing: 8px;
            }}
            QCheckBox::indicator {{
                width: 18px;
                height: 18px;
            }}
            QCheckBox::indicator:unchecked {{
                border: 2px solid #9CA3AF;
                border-radius: 4px;
                background-color: {LIGHT};
            }}
            QCheckBox::indicator:checked {{
                border: 2px solid {DARK};
                border-radius: 4px;
                background-color: {DARK};
            }}
            QCheckBox:hover {{
                color: #0f1a30;
            }}
        """)

        include_data_check = QCheckBox("Include Detailed Data")
        include_data_check.setChecked(True)
        include_data_check.setStyleSheet(f"""
            QCheckBox {{
                color: {DARK};
                font-size: 14px;
                font-weight: 500;
                background-color: transparent;
                spacing: 8px;
            }}
            QCheckBox::indicator {{
                width: 18px;
                height: 18px;
            }}
            QCheckBox::indicator:unchecked {{
                border: 2px solid #9CA3AF;
                border-radius: 4px;
                background-color: {LIGHT};
            }}
            QCheckBox::indicator:checked {{
                border: 2px solid {DARK};
                border-radius: 4px;
                background-color: {DARK};
            }}
            QCheckBox:hover {{
                color: #0f1a30;
            }}
        """)

        format_layout = QHBoxLayout()
        format_label = QLabel("Format:")
        format_label.setStyleSheet(f"""
            color: {DARK};
            font-size: 14px;
            font-weight: 600;
        """)

        export_format_combo = QComboBox()
        export_format_combo.addItems(["PDF Document", "CSV Data"])
        export_format_combo.setMinimumHeight(35)
        export_format_combo.setStyleSheet(f"""
            QComboBox {{
                background-color: {LIGHT};
                color: {DARK};
                border: 1px solid #D1D5DB;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 14px;
                font-weight: 500;
                min-width: 150px;
            }}
            QComboBox:hover {{
                border: 1px solid {DARK};
            }}
            QComboBox::drop-down {{
                border: none;
                padding-right: 10px;
            }}
            QComboBox::down-arrow {{
                image: none;
                border-left: 5px solid transparent;
                border-right: 5px solid transparent;
                border-top: 5px solid {DARK};
            }}
            QComboBox QAbstractItemView {{
                background-color: {LIGHT};
                color: {DARK};
                border: 1px solid #D1D5DB;
                border-radius: 6px;
                padding: 8px;
                selection-background-color: {DARK};
                selection-color: {LIGHT};
                font-size: 13px;
            }}
        """)

        format_layout.addWidget(format_label)
        format_layout.addWidget(export_format_combo)
        format_layout.addStretch()

        options_layout.addWidget(include_chart_check)
        options_layout.addWidget(include_data_check)
        options_layout.addLayout(format_layout)
        options_layout.addStretch()

        layout.addWidget(options_group)

        # ========== BUTTONS ==========
        button_container = QWidget()
        button_container.setStyleSheet("background-color: transparent;")
        button_layout = QHBoxLayout(button_container)
        button_layout.setContentsMargins(0, 10, 0, 0)

        button_layout.addStretch()  # Push buttons to the right

        cancel_btn = QPushButton("Cancel")
        cancel_btn.setFixedSize(100, 40)
        cancel_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        cancel_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: #6B7280;
                color: {LIGHT};
                border: 2px solid #6B7280;
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
            }}
            QPushButton:hover {{
                background-color: #4B5563;
                border: 2px solid #4B5563;
            }}
            QPushButton:pressed {{
                background-color: #374151;
                border: 2px solid #374151;
            }}
        """)
        cancel_btn.clicked.connect(dlg.reject)

        export_btn = QPushButton("Export")
        export_btn.setFixedSize(100, 40)
        export_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        export_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {DARK};
                color: {LIGHT};
                border: 2px solid {DARK};
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
            }}
            QPushButton:hover {{
                background-color: #0f1a30;
                border: 2px solid #0f1a30;
            }}
            QPushButton:pressed {{
                background-color: #021939;
                border: 2px solid #021939;
            }}
        """)

        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(export_btn)

        layout.addWidget(button_container)

        # Connect custom range visibility
        if custom_radio:
            custom_radio.toggled.connect(custom_range_container.setVisible)



        def on_export():
            from PyQt6.QtWidgets import QMessageBox

            selected_radio = period_button_group.checkedButton()
            if not selected_radio:
                QMessageBox.warning(dlg, "Selection Required", "Please select a time period.")
                return

            period = radio_buttons.get(selected_radio, "all")

            # Get date range
            start_date = None
            end_date = None

            if period == "custom":
                start_date = export_start_date.date().toString("yyyy-MM-dd")
                end_date = export_end_date.date().toString("yyyy-MM-dd")

                if export_start_date.date() > export_end_date.date():
                    QMessageBox.warning(dlg, "Invalid Date", "Start date must be before end date.")
                    return
            elif period == "all":
                start_date = None
                end_date = None
            else:
                end_date = QDate.currentDate().toString("yyyy-MM-dd")

                if period == "week":
                    start_date = QDate.currentDate().addDays(-7).toString("yyyy-MM-dd")
                elif period == "month":
                    start_date = QDate.currentDate().addMonths(-1).toString("yyyy-MM-dd")
                elif period == "3months":
                    start_date = QDate.currentDate().addMonths(-3).toString("yyyy-MM-dd")
                elif period == "6months":
                    start_date = QDate.currentDate().addMonths(-6).toString("yyyy-MM-dd")
                elif period == "year":
                    start_date = QDate.currentDate().addYears(-1).toString("yyyy-MM-dd")

            # Store export parameters
            dlg.export_params = {
                'period': period,
                'start_date': start_date,
                'end_date': end_date,
                'include_chart': include_chart_check.isChecked(),
                'include_data': include_data_check.isChecked(),
                'format': export_format_combo.currentText(),
                'violations_data': violations_data
            }

            dlg.accept()

        export_btn.clicked.connect(on_export)

        button_layout.addWidget(cancel_btn)
        button_layout.addWidget(export_btn)
        layout.addWidget(button_container)

        return dlg

    def process_export(self, dialog, violations_data):
        """Process export request - Shows progress dialog and runs export"""
        try:
            # Get export parameters from dialog
            if not hasattr(dialog, 'export_params'):
                QMessageBox.warning(self, "Export Error", "No export parameters found.")
                return False

            params = dialog.export_params

            # Get save file location
            file_filter = "PDF Files (*.pdf)" if params['format'] == "PDF Document" else "CSV Files (*.csv)"
            default_ext = ".pdf" if params['format'] == "PDF Document" else ".csv"
            default_name = f"violations_report_{QDate.currentDate().toString('yyyyMMdd')}{default_ext}"

            file_path, _ = QFileDialog.getSaveFileName(
                self,
                "Save Export File",
                default_name,
                file_filter
            )

            if not file_path:
                return False

            # Create and show progress dialog
            progress_dialog = QProgressDialog("Preparing export...", None, 0, 0, self)
            progress_dialog.setWindowTitle("Exporting")
            progress_dialog.setWindowModality(Qt.WindowModality.WindowModal)
            progress_dialog.setCancelButton(None)  # Remove cancel button
            progress_dialog.setMinimumDuration(0)  # Show immediately
            progress_dialog.show()

            # Force UI update
            QApplication.processEvents()

            # Import ExportWorker from controller
            from Controller.export_worker import ExportWorker

            # Create export worker
            export_type = 'pdf' if params['format'] == 'PDF Document' else 'csv'
            worker = ExportWorker(
                export_type=export_type,
                data=params['violations_data'],
                file_path=file_path,
                params={
                    'period': params['period'],
                    'start_date': params['start_date'],
                    'end_date': params['end_date'],
                    'include_chart': params['include_chart'],
                    'include_data': params['include_data']
                }
            )

            # Connect progress signal
            worker.progress.connect(progress_dialog.setLabelText)

            # Create a flag to track completion
            worker.finished.connect(lambda success, msg: setattr(worker, '_completed', True))
            worker._completed = False

            # Start worker
            worker.start()

            # Wait for worker to finish, but keep UI responsive
            while not worker._completed:
                QApplication.processEvents()
                worker.wait(50)  # Wait 50ms between checks

            # Close progress dialog
            progress_dialog.close()

            # Show result
            if worker.exitCode() == 0:
                QMessageBox.information(self, "Export Complete",
                                        f"Export completed successfully!\nSaved to: {file_path}")
                return True
            else:
                QMessageBox.warning(self, "Export Failed", "Failed to generate export file.")
                return False

        except Exception as e:
            QMessageBox.warning(self, "Export Error", f"Error during export: {str(e)}")
            return False


    def get_icon_path(self, icon_filename):
        """Get the correct path for icons in the View/icons folder"""
        # Get the directory where this view file is located
        view_dir = os.path.dirname(os.path.abspath(__file__))
        icon_path = os.path.join(view_dir, "icons", icon_filename)

        # Check if file exists
        if os.path.exists(icon_path):
            return icon_path
        else:
            print(f"Warning: Icon not found at {icon_path}")
            return None