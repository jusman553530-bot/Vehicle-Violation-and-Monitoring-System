# View/staff_dashboard_view.py - COMPLETE REWRITE
from PyQt6.QtWidgets import (
    QWidget, QLabel, QPushButton, QVBoxLayout, QHBoxLayout,
    QFrame, QScrollArea, QLineEdit, QComboBox, QFormLayout,
    QDateEdit, QTimeEdit, QSizePolicy, QMessageBox, QDialog
)
from PyQt6.QtCore import Qt, QDate, QTime, QSize, QRegularExpression
from PyQt6.QtGui import QFont, QIcon, QRegularExpressionValidator, QIntValidator
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import os

PRIMARY = "#D6DCE3"
DARK = "#152238"
LIGHT = "#FFFFFF"


class StaffDashboardView(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Staff Dashboard")
        self.setStyleSheet(f"background-color:{PRIMARY};")
        self.showMaximized()

        # UI State
        self.active_tab_button = None
        self.current_user_name = ""
        self.current_user_id = None

        # Initialize UI elements
        self.btn_overview = None
        self.btn_register = None
        self.btn_view = None
        self.btn_account = None

        # Register page elements
        self.register_fields = {}
        self.submit_violation_btn = None

        # View page elements
        self.search_input = None
        self.status_filter = None
        self.violation_items = []

        # Account page elements
        self.name_input = None
        self.new_pass_input = None
        self.confirm_pass_input = None
        self.save_account_btn = None
        self.logout_btn = None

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
        self.btn_account = QPushButton(" Account Management")

        # Set icons
        self.btn_overview.setIcon(self.get_icon("overview.png"))
        self.btn_register.setIcon(self.get_icon("add.png"))
        self.btn_view.setIcon(self.get_icon("list.png"))
        self.btn_account.setIcon(self.get_icon("account.png"))

        # Initial active tab
        self.style_tab(self.btn_overview, True)
        self.active_tab_button = self.btn_overview

        # Style the rest as inactive
        for btn in (self.btn_register, self.btn_view, self.btn_account):
            self.style_tab(btn, False)

        nav_layout.addWidget(self.btn_overview)
        nav_layout.addWidget(self.btn_register)
        nav_layout.addWidget(self.btn_view)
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
        self.page_account = None

    def get_icon(self, icon_filename):
        """Get icon from View/icons folder"""
        view_dir = os.path.dirname(os.path.abspath(__file__))
        icon_path = os.path.join(view_dir, "icons", icon_filename)

        if os.path.exists(icon_path):
            return QIcon(icon_path)
        else:
            print(f"Note: Icon not found at {icon_path}")
            return QIcon()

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

    def build_overview_page(self, stats, recent_violations, violation_counts):
        """Build overview page UI"""
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setSpacing(16)
        layout.setContentsMargins(0, 0, 0, 0)

        # Statistics row
        stat_row = QHBoxLayout()
        stat_row.setSpacing(12)

        stat_row.addWidget(self.create_stat_card("Total Violations", str(stats['total'])))
        stat_row.addWidget(self.create_stat_card("Pending", str(stats['pending'])))
        stat_row.addWidget(self.create_stat_card("Resolved", str(stats['resolved'])))
        stat_row.addWidget(self.create_stat_card("Total Fines", f"${stats['total_fines']:.2f}"))

        layout.addLayout(stat_row)

        # Chart row
        chart_row = QHBoxLayout()
        chart_row.setSpacing(12)

        left_column = QVBoxLayout()
        left_column.setSpacing(12)
        left_column.addWidget(self.build_violations_summary(recent_violations))
        left_column.addStretch()

        right_column = QVBoxLayout()
        right_column.setSpacing(12)
        right_column.addWidget(self.build_pie_chart(violation_counts, stats['total']))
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

    def build_violations_summary(self, recent_violations):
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

        subtitle = QLabel("Latest violations")
        subtitle.setStyleSheet("font-size: 12px; color: #6B7280; border: none;")
        layout.addWidget(subtitle)

        if not recent_violations:
            empty_container = self.create_empty_state("📄", "No violations recorded yet")
            layout.addWidget(empty_container, stretch=1)
        else:
            violations_widget = QWidget()
            violations_widget.setStyleSheet("background-color: transparent;")
            violations_layout = QVBoxLayout(violations_widget)
            violations_layout.setContentsMargins(0, 0, 0, 0)
            violations_layout.setSpacing(10)

            for i, violation in enumerate(recent_violations):
                item_widget = self.create_violation_summary_item(violation)
                violations_layout.addWidget(item_widget)

                if i < len(recent_violations) - 1:
                    separator = QFrame()
                    separator.setFrameShape(QFrame.Shape.HLine)
                    separator.setStyleSheet("background-color: #E5E7EB;")
                    separator.setFixedHeight(1)
                    violations_layout.addWidget(separator)

            violations_layout.addStretch()
            layout.addWidget(violations_widget, stretch=1)

        return frame

    def create_violation_summary_item(self, violation):
        """Create a violation summary item for overview page"""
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
        return item_widget

    def build_pie_chart(self, violation_counts, total_violations):
        """Build pie chart widget"""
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

        title = QLabel("Violations by Type")
        title.setStyleSheet(f"""
            color: {DARK};
            font-size: 16px;
            font-weight: bold;
            border: none;
        """)
        layout.addWidget(title)

        subtitle = QLabel("Distribution of different violation types")
        subtitle.setStyleSheet("font-size: 12px; color: #6B7280; border: none;")
        layout.addWidget(subtitle)

        canvas = self.create_pie_chart_canvas(violation_counts, total_violations)
        canvas.setMinimumHeight(200)
        layout.addWidget(canvas)

        return frame

    def create_pie_chart_canvas(self, violation_counts, total_violations):
        """Create matplotlib pie chart canvas"""
        fig = Figure(figsize=(6, 3))
        ax = fig.add_subplot(111)

        if not violation_counts:
            ax.text(0.5, 0.5, 'No violations recorded',
                    horizontalalignment='center', verticalalignment='center',
                    transform=ax.transAxes, fontsize=12, color=DARK)
            ax.set_axis_off()
        else:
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
            ax.set_title(f'Total Violations: {total_violations}',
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

        # Create input fields
        vehicle_input = QLineEdit()
        vehicle_input.setPlaceholderText("e.g., ABC-123")
        regex = QRegularExpression("^[A-Z]{3}-\\d{3}$")
        validator = QRegularExpressionValidator(regex)
        vehicle_input.setValidator(validator)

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

        location_input = QLineEdit()
        location_input.setPlaceholderText("e.g., Main Street, Downtown")

        date_input = QDateEdit()
        date_input.setDate(QDate.currentDate())
        date_input.setDisplayFormat("dd/MM/yyyy")

        time_input = QTimeEdit()
        time_input.setTime(QTime.currentTime())
        time_input.setDisplayFormat("hh:mm AP")

        fine_input = QLineEdit()
        fine_input.setPlaceholderText("e.g., 150")
        fine_validator = QIntValidator(0, 1000000)
        fine_input.setValidator(fine_validator)

        # Store fields
        self.register_fields = {
            "vehicle": vehicle_input,
            "violation": violation_input,
            "location": location_input,
            "date": date_input,
            "time": time_input,
            "fine": fine_input
        }

        # Style fields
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

        # Add fields to form
        field_list = list(self.register_fields.items())
        mid_point = (len(field_list) + 1) // 2

        for i, (field_name, widget) in enumerate(field_list):
            label_text = field_name.replace('_', ' ').title() + ":"
            label_widget = QLabel(label_text)
            label_widget.setStyleSheet(f"color: {DARK}; font-size: 14px; font-weight: bold;")

            if i < mid_point:
                left_column.addRow(label_widget, widget)
            else:
                right_column.addRow(label_widget, widget)

        grid.addLayout(left_column)
        grid.addLayout(right_column)
        container_layout.addLayout(grid)
        container_layout.addSpacing(20)

        # Submit button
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

        # Main layout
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
        """Get data from register form"""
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
        """Clear the register form"""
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

    def display_violations_list(self, violations):
        """Display violations in the view page"""
        # Clear existing content
        while self.violations_layout.count():
            item = self.violations_layout.takeAt(0)
            widget = item.widget()
            if widget:
                widget.setParent(None)

        self.violation_items = []  # Clear old items

        if not violations:
            empty_container = self.create_empty_state("📄", "No violations recorded yet")
            self.violations_layout.addWidget(empty_container)
            return

        column_ratios = [2, 2, 3, 1, 1, 1, 1, 2]
        headers = ["Vehicle", "Violation", "Location", "Date", "Time", "Fine", "Status", "Actions"]

        main_container = QWidget()
        main_container.setStyleSheet(f"background-color: {LIGHT};")
        main_layout = QVBoxLayout(main_container)
        main_layout.setSpacing(0)
        main_layout.setContentsMargins(0, 0, 0, 0)

        # Header
        header_widget = self.create_violations_header(column_ratios, headers)
        main_layout.addWidget(header_widget)

        # Separator
        separator = QFrame()
        separator.setFrameShape(QFrame.Shape.HLine)
        separator.setStyleSheet("background-color: #E5E7EB;")
        separator.setFixedHeight(1)
        main_layout.addWidget(separator)

        # Items scroll area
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

        # Add violation items
        for i, data in enumerate(violations):
            violation_widget = self.create_violation_list_item(data, i, column_ratios)
            self.violation_items.append(violation_widget)
            items_layout.addWidget(violation_widget)

        items_layout.addStretch()
        items_scroll.setWidget(items_container)
        main_layout.addWidget(items_scroll, stretch=1)

        self.violations_layout.addWidget(main_container, stretch=1)

    def create_violations_header(self, column_ratios, headers):
        """Create violations list header"""
        header_widget = QWidget()
        header_widget.setFixedHeight(40)
        header_widget.setStyleSheet(f"""
            background-color: {LIGHT};
            border-bottom: 2px solid #E5E7EB;
        """)
        header_layout = QHBoxLayout(header_widget)
        header_layout.setContentsMargins(20, 0, 20, 0)
        header_layout.setSpacing(0)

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

        return header_widget

    def create_violation_list_item(self, data, row_index, column_ratios):
        """Create a single violation item for the list"""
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
        status_container = self.create_status_label(data.get("status_name", "pending"))
        layout.addWidget(status_container, stretch=column_ratios[6])

        # 8. Actions container
        actions_container = QWidget()
        actions_container.setObjectName(f"actions_{row_index}")
        actions_layout = QHBoxLayout(actions_container)
        actions_layout.setContentsMargins(10, 0, 10, 0)
        actions_layout.setSpacing(4)

        # Store actions container
        widget.actions_container = actions_container

        layout.addWidget(actions_container, stretch=column_ratios[7])

        return widget

    def create_status_label(self, status_text):
        """Create status label widget"""
        if status_text == "pending":
            status_style = "background-color: #f59e0b; color: white; border-radius: 4px; padding: 1px 3px; font-size: 12px; font-weight: bold;"
            status_display = "Pending"
        elif status_text == "resolved":
            status_style = "background-color: #07e03a; color: white; border-radius: 4px; padding: 1px 3px; font-size: 12px; font-weight: bold;"
            status_display = "Resolved"
        else:
            status_style = f"background-color: {DARK}; color: white; border-radius: 4px; padding: 4px 8px; font-size: 10px; font-weight: bold;"
            status_display = status_text.capitalize()

        container = QWidget()
        layout = QHBoxLayout(container)
        layout.setContentsMargins(10, 0, 10, 0)
        layout.setSpacing(0)

        label = QLabel(status_display)
        label.setStyleSheet(status_style)
        label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        label.setFixedSize(70, 24)
        layout.addWidget(label)
        layout.addStretch()

        return container

    def add_violation_action_buttons(self, violation_widget, violation_data):
        """Add action buttons (Edit, Resolve, Print) to a violation item"""
        from PyQt6.QtGui import QIcon
        from PyQt6.QtCore import QSize

        actions_container = violation_widget.actions_container

        # Check if violation is already resolved
        status_text = violation_data.get("status_name", "pending")
        is_resolved = status_text == "resolved"

        # Edit button
        edit_btn = QPushButton()
        edit_btn.setIcon(self.get_icon("edit.png"))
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

        # Resolve button
        resolve_btn = QPushButton()
        resolve_btn.setIcon(self.get_icon("resolve.png"))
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

        # Print button
        print_btn = QPushButton()
        print_btn.setIcon(self.get_icon("print.png"))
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

        # Store buttons in widget
        violation_widget.edit_btn = edit_btn
        violation_widget.resolve_btn = resolve_btn
        violation_widget.print_btn = print_btn

        # Add buttons to container
        actions_layout = actions_container.layout()
        actions_layout.addWidget(edit_btn)
        actions_layout.addWidget(resolve_btn)
        actions_layout.addWidget(print_btn)
        actions_layout.addStretch()

    def create_empty_state(self, icon, message):
        """Create empty state widget"""
        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 50, 0, 50)
        layout.addStretch()

        icon_label = QLabel(icon)
        icon_label.setStyleSheet("font-size: 48px;")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_label)

        message_label = QLabel(message)
        message_label.setStyleSheet(f"color: {DARK}; font-size: 14px; font-weight: 500;")
        message_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(message_label)

        layout.addStretch()
        return container

    def build_account_page(self, user_details):
        """Build account management page UI with buttons on bottom right"""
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

        # Title section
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

        # Form section
        form_section = QWidget()
        form_section.setStyleSheet("background-color: transparent;")
        form_layout = QVBoxLayout(form_section)
        form_layout.setContentsMargins(0, 0, 0, 0)
        form_layout.setSpacing(20)

        # Name field
        name_container = QWidget()
        name_container.setStyleSheet("background-color: transparent;")
        name_vbox = QVBoxLayout(name_container)
        name_vbox.setContentsMargins(0, 0, 0, 0)
        name_vbox.setSpacing(8)

        name_label = QLabel("Full Name:")
        name_label.setStyleSheet(f"color: {DARK}; font-size: 14px; font-weight: bold; border: none;")

        self.name_input = QLineEdit(user_details.get("name", ""))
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

        # Username display (read-only)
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

        username_value = QLabel(self.current_user_name)
        username_value.setStyleSheet(f"color: {DARK}; font-size: 14px; font-weight: 500;")
        username_display_layout.addWidget(username_value)

        username_vbox.addWidget(username_label)
        username_vbox.addWidget(username_display)
        form_layout.addWidget(username_container)

        # Password section
        password_section = QWidget()
        password_section.setStyleSheet("background-color: transparent;")
        password_vbox = QVBoxLayout(password_section)
        password_vbox.setContentsMargins(0, 0, 0, 0)
        password_vbox.setSpacing(8)

        password_title = QLabel("Change Password")
        password_title.setStyleSheet(
            f"color: {DARK}; font-size: 16px; font-weight: bold; margin-top: 10px; border: none;")
        password_vbox.addWidget(password_title)

        # New password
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

        # Confirm password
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

        # =========== BUTTONS CONTAINER - BOTTOM RIGHT ===========
        # Add stretch to push everything up
        card_layout.addStretch()

        # Create buttons container
        buttons_container = QWidget()
        buttons_container.setStyleSheet("background-color: transparent;")
        buttons_layout = QHBoxLayout(buttons_container)
        buttons_layout.setContentsMargins(0, 0, 0, 0)
        buttons_layout.setSpacing(15)

        # Add stretch to push buttons to the right
        buttons_layout.addStretch()

        # Save Changes button
        self.save_account_btn = QPushButton("Save Changes")
        self.save_account_btn.setFixedSize(150, 45)
        self.save_account_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {DARK};
                color: {LIGHT};
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
            }}
            QPushButton:hover {{
                background-color: #0f1a30;
            }}
        """)

        # Logout button
        self.logout_btn = QPushButton("Logout")
        self.logout_btn.setFixedSize(120, 45)
        self.logout_btn.setStyleSheet("""
            QPushButton {
                background-color: #EF4444;
                color: white;
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #DC2626;
            }
        """)

        # Add buttons to the right side
        buttons_layout.addWidget(self.save_account_btn)
        buttons_layout.addWidget(self.logout_btn)

        card_layout.addWidget(buttons_container)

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

    def show_error_message(self, message):
        """Show error message"""
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.setWindowTitle("Error")
        msg.setText(message)
        msg.exec()

    def show_success_message(self, message):
        """Show success message"""
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setWindowTitle("Success")
        msg.setText(message)
        msg.exec()

    def confirm_logout(self):
        """Show logout confirmation dialog"""
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Question)
        msg.setWindowTitle("Confirm Logout")
        msg.setText("Are you sure you want to logout?")
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        # Apply custom styling
        msg.setStyleSheet(f"""
            QMessageBox {{
                background-color: {PRIMARY};
                color: {DARK};
                font-size: 14px;
            }}
            QMessageBox QLabel {{
                color: {DARK};
                font-size: 14px;
                font-weight: 500;
            }}
        """)

        # Style buttons
        yes_btn = msg.button(QMessageBox.StandardButton.Yes)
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
        """)

        no_btn = msg.button(QMessageBox.StandardButton.No)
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
        """)

        return msg.exec() == QMessageBox.StandardButton.Yes

    def confirm_resolve(self, violation):
        """Show resolve confirmation dialog"""
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Question)
        msg.setWindowTitle("Resolve Violation")
        msg.setText(f"Mark violation for vehicle {violation['vehicle_number']} as resolved?")
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        # Apply custom styling
        msg.setStyleSheet(f"""
            QMessageBox {{
                background-color: {PRIMARY};
                color: {DARK};
                font-size: 14px;
            }}
            QMessageBox QLabel {{
                color: {DARK};
                font-size: 14px;
                font-weight: 500;
            }}
        """)

        # Style buttons
        yes_btn = msg.button(QMessageBox.StandardButton.Yes)
        yes_btn.setText("Yes, Resolve")
        yes_btn.setStyleSheet("""
            QPushButton {
                background-color: #059669;
                color: white;
                border: 2px solid #059669;
                border-radius: 6px;
                padding: 8px 20px;
                font-size: 14px;
                font-weight: bold;
                min-width: 100px;
            }
        """)

        no_btn = msg.button(QMessageBox.StandardButton.No)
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
        """)

        return msg.exec() == QMessageBox.StandardButton.Yes

    def show_edit_dialog(self, violation_data, save_callback):
        """Show edit violation dialog (for staff)"""
        # Create the dialog
        dlg = self.create_edit_violation_dialog(violation_data)

        # Add Save and Cancel buttons
        from PyQt6.QtWidgets import QPushButton, QDialogButtonBox

        save_btn = QPushButton("Save Changes")
        save_btn.setStyleSheet(f"""
            QPushButton {{
                background-color: {DARK};
                color: {LIGHT};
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

        # Connect buttons
        def save_handler():
            # Get updated data from dialog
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
            # Call the callback
            save_callback(violation_data.get("violation_id"), updated_data)
            dlg.accept()

        save_btn.clicked.connect(save_handler)
        cancel_btn.clicked.connect(dlg.reject)

        # Add buttons to dialog
        dlg.button_layout.addStretch()
        dlg.button_layout.addWidget(cancel_btn)
        dlg.button_layout.addWidget(save_btn)

        # Show dialog
        dlg.exec()

    def confirm_resolve(self, violation):
        """Show resolve confirmation dialog"""
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Question)
        msg.setWindowTitle("Resolve Violation")
        msg.setText(f"Mark violation for vehicle {violation['vehicle_number']} as resolved?")
        msg.setStandardButtons(QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No)

        # Apply custom styling
        msg.setStyleSheet(f"""
            QMessageBox {{
                background-color: {PRIMARY};
                color: {DARK};
                font-size: 14px;
            }}
            QMessageBox QLabel {{
                color: {DARK};
                font-size: 14px;
                font-weight: 500;
            }}
        """)

        # Style buttons
        yes_btn = msg.button(QMessageBox.StandardButton.Yes)
        yes_btn.setText("Yes, Resolve")
        yes_btn.setStyleSheet("""
            QPushButton {
                background-color: #059669;
                color: white;
                border: 2px solid #059669;
                border-radius: 6px;
                padding: 8px 20px;
                font-size: 14px;
                font-weight: bold;
                min-width: 100px;
            }
            QPushButton:hover {
                background-color: #047857;
                border: 2px solid #047857;
            }
        """)

        no_btn = msg.button(QMessageBox.StandardButton.No)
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

        return msg.exec() == QMessageBox.StandardButton.Yes

    def show_success_message(self, message):
        """Show success message"""
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Information)
        msg.setWindowTitle("Success")
        msg.setText(message)
        msg.setStyleSheet(f"""
            QMessageBox {{
                background-color: {PRIMARY};
                color: {DARK};
                font-size: 14px;
            }}
        """)
        msg.exec()

    def show_error_message(self, message):
        """Show error message"""
        msg = QMessageBox(self)
        msg.setIcon(QMessageBox.Icon.Warning)
        msg.setWindowTitle("Error")
        msg.setText(message)
        msg.setStyleSheet(f"""
            QMessageBox {{
                background-color: {PRIMARY};
                color: {DARK};
                font-size: 14px;
            }}
        """)
        msg.exec()