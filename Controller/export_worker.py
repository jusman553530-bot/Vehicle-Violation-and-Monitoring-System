# Controller/export_worker.py - THREAD-SAFE VERSION
from PyQt6.QtCore import QThread, pyqtSignal, QDate
import csv
import io
import tempfile
import os


class ExportWorker(QThread):
    """Worker thread for export operations"""
    finished = pyqtSignal(bool, str)  # success, message
    progress = pyqtSignal(str)  # progress updates

    def __init__(self, export_type, data, file_path, params):
        super().__init__()
        self.export_type = export_type  # 'pdf' or 'csv'
        self.data = data
        self.file_path = file_path
        self.params = params

    def run(self):
        """Main thread execution with timeout check"""
        import time
        start_time = time.time()

        try:
            if self.export_type == 'pdf':
                self.progress.emit("Generating PDF...")
                success = self._generate_pdf()
            else:
                self.progress.emit("Generating CSV...")
                success = self._generate_csv()

            # Check if it took too long
            elapsed = time.time() - start_time
            print(f"Export took {elapsed:.2f} seconds")

            if success:
                self.finished.emit(True, f"Export completed successfully!\nSaved to: {self.file_path}")
            else:
                self.finished.emit(False, "Failed to generate export file.")

        except Exception as e:
            print(f"Export error after {time.time() - start_time:.2f}s: {e}")
            self.finished.emit(False, f"Error during export: {str(e)}")

    def _generate_pdf(self):
        """Generate PDF export with chart and data"""
        try:
            from reportlab.lib.pagesizes import A4
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.lib.units import inch
            from reportlab.lib import colors

            # Create PDF document
            doc = SimpleDocTemplate(self.file_path, pagesize=A4)
            story = []

            styles = getSampleStyleSheet()

            # Custom styles
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Title'],
                fontSize=20,
                spaceAfter=20,
                alignment=1  # Center
            )

            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontSize=14,
                spaceAfter=10,
                textColor=colors.HexColor('#152238')
            )

            normal_style = ParagraphStyle(
                'CustomNormal',
                parent=styles['Normal'],
                fontSize=10,
                spaceAfter=5
            )

            # Title
            story.append(Paragraph("Violations Report", title_style))

            # Report details
            period_map = {
                'week': 'Last Week',
                'month': 'Last Month',
                '3months': 'Last 3 Months',
                '6months': 'Last 6 Months',
                'year': 'Last Year',
                'custom': 'Custom Range',
                'all': 'All Time'
            }

            period_text = period_map.get(self.params['period'], self.params['period'])

            if self.params['period'] == 'custom':
                date_range = f"{self.params['start_date']} to {self.params['end_date']}"
            elif self.params['period'] == 'all':
                date_range = "All Time"
            else:
                date_range = f"{self.params['start_date']} to {self.params['end_date']}"

            details = [
                f"<b>Report Period:</b> {period_text}",
                f"<b>Date Range:</b> {date_range}",
                f"<b>Total Violations:</b> {len(self.data)}",
                f"<b>Generated:</b> {QDate.currentDate().toString('dd/MM/yyyy')}"
            ]

            for detail in details:
                story.append(Paragraph(detail, normal_style))

            story.append(Spacer(1, 20))

            # Add statistics
            if self.data:
                # Calculate statistics
                total_fines = sum(float(v.get('fine_amount', 0)) for v in self.data)
                pending_count = sum(1 for v in self.data if v.get('status_name') == 'pending')
                resolved_count = sum(1 for v in self.data if v.get('status_name') == 'resolved')

                stats = [
                    f"<b>Total Fines:</b> ${total_fines:.2f}",
                    f"<b>Pending Violations:</b> {pending_count}",
                    f"<b>Resolved Violations:</b> {resolved_count}"
                ]

                for stat in stats:
                    story.append(Paragraph(stat, normal_style))

                story.append(Spacer(1, 20))

            # Add pie chart if requested
            chart_path = None
            if self.params.get('include_chart') and self.data:
                story.append(Paragraph("Violations Distribution", heading_style))

                # Generate pie chart - using non-interactive backend
                chart_path = self._generate_pie_chart_for_pdf()
                if chart_path and os.path.exists(chart_path):
                    img = Image(chart_path, width=6 * inch, height=3 * inch)
                    story.append(img)
                    story.append(Spacer(1, 10))

                story.append(Spacer(1, 20))

            # Add detailed data if requested
            if self.params.get('include_data') and self.data:
                story.append(Paragraph("Detailed Violations Data", heading_style))

                # Create table data
                table_data = [['Vehicle', 'Violation', 'Date', 'Time', 'Location', 'Fine', 'Status']]

                for violation in self.data[:50]:  # Limit to 50 rows for readability
                    table_data.append([
                        violation.get('vehicle_number', ''),
                        violation.get('violation_name', ''),
                        violation.get('violation_date', ''),
                        violation.get('violation_time', ''),
                        violation.get('location', ''),
                        f"${float(violation.get('fine_amount', 0)):.2f}",
                        violation.get('status_name', '').capitalize()
                    ])

                # Create table
                table = Table(table_data,
                              colWidths=[0.8 * inch, 1.2 * inch, 0.8 * inch, 0.6 * inch, 1.5 * inch, 0.7 * inch,
                                         0.8 * inch])
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#152238')),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
                    ('ALIGN', (0, 0), (-1, 0), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 9),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.white),
                    ('TEXTCOLOR', (0, 1), (-1, -1), colors.black),
                    ('ALIGN', (0, 1), (-1, -1), 'LEFT'),
                    ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 1), (-1, -1), 8),
                    ('GRID', (0, 0), (-1, -1), 1, colors.grey),
                    ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.whitesmoke, colors.white]),
                ]))

                story.append(table)

                if len(self.data) > 50:
                    story.append(Spacer(1, 10))
                    story.append(Paragraph(f"* Showing 50 of {len(self.data)} total violations", normal_style))

            # Build PDF
            doc.build(story)

            # Clean up temporary files
            if chart_path and os.path.exists(chart_path):
                os.remove(chart_path)

            return True

        except Exception as e:
            print(f"PDF generation error: {e}")
            return False

    def _generate_csv(self):
        """Generate CSV export"""
        try:
            if not self.data:
                # Create empty file
                with open(self.file_path, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerow(['No data to export'])
                return True

            # Get headers from first item
            headers = list(self.data[0].keys())

            with open(self.file_path, 'w', newline='', encoding='utf-8') as csvfile:
                writer = csv.DictWriter(csvfile, fieldnames=headers)
                writer.writeheader()
                writer.writerows(self.data)

            return True

        except Exception as e:
            print(f"CSV generation error: {e}")
            return False

    def _generate_pie_chart_for_pdf(self):
        """Generate pie chart image for PDF export - Thread-safe version"""
        try:
            # Use non-interactive backend to avoid GUI threading issues
            import matplotlib
            matplotlib.use('Agg')  # Use non-interactive backend
            import matplotlib.pyplot as plt
            import colorsys

            # Calculate violation counts by type
            violation_counts = {}
            for violation in self.data:
                violation_type = violation.get("violation_name", "Unknown")
                violation_counts[violation_type] = violation_counts.get(violation_type, 0) + 1

            if not violation_counts:
                return None

            # Create pie chart
            fig, ax = plt.subplots(figsize=(8, 4), dpi=150)
            labels = list(violation_counts.keys())
            sizes = list(violation_counts.values())

            colors = ['#FF6B6B', '#4ECDC4', '#45B7D1', '#96CEB4', '#FFEAA7',
                      '#DDA0DD', '#98D8C8', '#F7DC6F', '#BB8FCE', '#85C1E9']

            # Generate additional colors if needed
            if len(labels) > len(colors):
                for i in range(len(labels) - len(colors)):
                    hue = i / max(len(labels) - len(colors), 1)
                    rgb = colorsys.hsv_to_rgb(hue, 0.7, 0.9)
                    colors.append('#{:02x}{:02x}{:02x}'.format(
                        int(rgb[0] * 255), int(rgb[1] * 255), int(rgb[2] * 255)))

            # Create pie chart
            wedges, texts, autotexts = ax.pie(
                sizes,
                labels=labels,
                colors=colors[:len(labels)],
                autopct='%1.1f%%',
                startangle=90
            )

            # Style the percentage text
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontweight('bold')

            ax.axis('equal')
            ax.set_title(f'Violations by Type (Total: {len(self.data)})', fontsize=12, pad=15)

            # Save to temporary file
            temp_file = tempfile.NamedTemporaryFile(suffix='.png', delete=False)
            plt.savefig(temp_file.name, dpi=150, bbox_inches='tight', facecolor='white')
            plt.close(fig)  # Close the figure to free memory

            return temp_file.name

        except Exception as e:
            print(f"Chart generation error: {e}")
            import traceback
            traceback.print_exc()
            return None