# models/violation_model.py
from .database import get_connection
from mysql.connector import Error


class ViolationModel:
    def __init__(self):
        self.violations = []

    def load_all(self):
        """Load all violations from database"""
        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("""
                           SELECT v.id                                      as violation_id,
                                  v.vehicle_number,
                                  vt.violation_name,
                                  v.location,
                                  DATE_FORMAT(v.violation_date, '%Y-%m-%d') as violation_date,
                                  TIME_FORMAT(v.violation_time, '%H:%i')    as violation_time,
                                  v.fine_amount,
                                  s.status_name,
                                  u.name                                    as registered_by_name,
                                  v.notes,
                                  v.created_at
                           FROM violations v
                                    JOIN violation_types vt ON v.violation_type_id = vt.id
                                    JOIN status s ON v.status_id = s.id
                                    LEFT JOIN users u ON v.registered_by_user_id = u.id
                           ORDER BY v.created_at DESC
                           """)

            self.violations = cursor.fetchall()
            conn.close()
            return self.violations

        except Error as e:
            print(f"Error loading violations: {e}")
            return []

    def save(self, violation_data):
        """Save a new violation - returns (success, message)"""
        try:
            conn = get_connection()
            cursor = conn.cursor()

            # Extract data
            vehicle = violation_data["vehicle_number"]
            violation_name = violation_data["violation_name"]
            location = violation_data["location"]
            date = violation_data["violation_date"]
            time = violation_data["violation_time"]
            fine = violation_data["fine_amount"]
            user_id = violation_data.get("registered_by_user_id")

            # Convert fine to float for formatting
            try:
                fine_float = float(fine)
            except ValueError:
                return False, "Invalid fine amount format"

            # Get violation type ID
            cursor.execute("SELECT id FROM violation_types WHERE violation_name = %s",
                           (violation_name,))
            violation_type_result = cursor.fetchone()
            if not violation_type_result:
                return False, "Violation type not found"
            violation_type_id = violation_type_result[0]

            # Get pending status ID
            cursor.execute("SELECT id FROM status WHERE status_name = 'pending'")
            status_result = cursor.fetchone()
            if not status_result:
                return False, "Status not found"
            status_id = status_result[0]

            # Insert violation - USE THE STRING 'fine' HERE for database
            cursor.execute("""
                           INSERT INTO violations
                           (vehicle_number, violation_type_id, location, violation_date,
                            violation_time, fine_amount, status_id, registered_by_user_id)
                           VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
                           """, (vehicle, violation_type_id, location, date, time, fine, status_id, user_id))

            violation_id = cursor.lastrowid

            # Get user name for logging
            if user_id:
                cursor.execute("SELECT name FROM users WHERE id = %s", (user_id,))
                user_name_result = cursor.fetchone()
                user_name = user_name_result[0] if user_name_result else "Unknown"
            else:
                user_name = "System"

            # Log activity - USE fine_float for formatting
            cursor.execute("""
                           INSERT INTO activity_logs (user_id, user_name, action, details)
                           VALUES (%s, %s, %s, %s)
                           """, (
                user_id,
                user_name,
                "Created Violation",
                f"Vehicle: {vehicle} | Type: {violation_name} | Fine: ${fine_float:.2f} | Location: {location}"
            ))

            conn.commit()
            conn.close()

            # Refresh local data
            self.load_all()

            return True, f"Violation #{violation_id} saved successfully!"

        except Error as e:
            return False, f"Database error: {str(e)}"

    def update(self, violation_id, violation_data):
        """Update existing violation"""
        try:
            conn = get_connection()
            cursor = conn.cursor()

            # Get status ID
            status_name = "resolved" if violation_data.get("status") == "Resolved" else "pending"
            cursor.execute("SELECT id FROM status WHERE status_name = %s", (status_name,))
            status_result = cursor.fetchone()
            if not status_result:
                return False, "Status not found"
            status_id = status_result[0]

            # Get violation type ID
            cursor.execute("SELECT id FROM violation_types WHERE violation_name = %s",
                           (violation_data["violation_name"],))
            violation_type_result = cursor.fetchone()
            if not violation_type_result:
                return False, "Violation type not found"
            violation_type_id = violation_type_result[0]

            # Update violation
            cursor.execute("""
                           UPDATE violations
                           SET vehicle_number    = %s,
                               violation_type_id = %s,
                               location          = %s,
                               violation_date    = %s,
                               violation_time    = %s,
                               fine_amount       = %s,
                               status_id         = %s
                           WHERE id = %s
                           """, (
                               violation_data["vehicle_number"],
                               violation_type_id,
                               violation_data["location"],
                               violation_data["violation_date"],
                               violation_data["violation_time"],
                               violation_data["fine_amount"],
                               status_id,
                               violation_id
                           ))

            conn.commit()
            conn.close()

            # Refresh data
            self.load_all()

            return True, "Violation updated successfully!"

        except Error as e:
            return False, f"Database error: {str(e)}"

    def delete(self, violation_id, user_id=None, user_name="System"):
        """Delete a violation"""
        try:
            conn = get_connection()
            cursor = conn.cursor()

            # First get violation details for logging
            cursor.execute("""
                           SELECT v.vehicle_number, vt.violation_name
                           FROM violations v
                                    JOIN violation_types vt ON v.violation_type_id = vt.id
                           WHERE v.id = %s
                           """, (violation_id,))

            violation = cursor.fetchone()
            if not violation:
                return False, "Violation not found"

            vehicle_number, violation_name = violation

            # Log activity BEFORE deleting
            cursor.execute("""
                           INSERT INTO activity_logs (user_id, user_name, action, details)
                           VALUES (%s, %s, %s, %s)
                           """, (
                               user_id,
                               user_name,
                               "Deleted Violation",
                               f"Vehicle: {vehicle_number} | Type: {violation_name}"
                           ))

            # Delete violation
            cursor.execute("DELETE FROM violations WHERE id = %s", (violation_id,))

            conn.commit()
            conn.close()

            # Refresh data
            self.load_all()

            return True, "Violation deleted successfully!"

        except Error as e:
            return False, f"Database error: {str(e)}"

    def resolve(self, violation_id, user_id=None, user_name="System"):
        """Mark violation as resolved"""
        try:
            conn = get_connection()
            cursor = conn.cursor()

            # Get resolved status ID
            cursor.execute("SELECT id FROM status WHERE status_name = 'resolved'")
            status_result = cursor.fetchone()
            if not status_result:
                return False, "Status 'resolved' not found"
            status_id = status_result[0]

            # Get violation details for logging
            cursor.execute("""
                           SELECT v.vehicle_number, vt.violation_name
                           FROM violations v
                                    JOIN violation_types vt ON v.violation_type_id = vt.id
                           WHERE v.id = %s
                           """, (violation_id,))

            violation = cursor.fetchone()
            if not violation:
                return False, "Violation not found"

            vehicle_number, violation_name = violation

            # Update status
            cursor.execute("UPDATE violations SET status_id = %s WHERE id = %s",
                           (status_id, violation_id))

            # Log activity
            cursor.execute("""
                           INSERT INTO activity_logs (user_id, user_name, action, details)
                           VALUES (%s, %s, %s, %s)
                           """, (
                               user_id,
                               user_name,
                               "Resolved Violation",
                               f"Vehicle: {vehicle_number} | Type: {violation_name}"
                           ))

            conn.commit()
            conn.close()

            # Refresh data
            self.load_all()

            return True, "Violation marked as resolved!"

        except Error as e:
            return False, f"Database error: {str(e)}"

    def get_by_id(self, violation_id):
        """Get single violation by ID"""
        for violation in self.violations:
            if violation["violation_id"] == violation_id:
                return violation
        return None

    def get_violation_stats(self):
        """Calculate dashboard statistics"""
        if not self.violations:
            return {'total': 0, 'pending': 0, 'resolved': 0, 'total_fines': 0.0}

        pending_count = sum(1 for v in self.violations if v.get("status_name") == "pending")
        resolved_count = sum(1 for v in self.violations if v.get("status_name") == "resolved")
        total_fines = sum(float(v.get("fine_amount", 0)) for v in self.violations)

        return {
            'total': len(self.violations),
            'pending': pending_count,
            'resolved': resolved_count,
            'total_fines': total_fines
        }

    def search_and_filter(self, search_text, status_filter):
        """Search and filter violations - pure data logic"""
        filtered = []
        search_lower = search_text.lower()

        for violation in self.violations:
            # Search matching
            matches_search = True
            if search_text:
                matches_search = (
                        search_lower in violation["vehicle_number"].lower() or
                        search_lower in violation["violation_name"].lower() or
                        search_lower in violation["location"].lower() or
                        search_lower in violation["violation_date"].lower()
                )

            # Status filtering
            matches_status = False
            if status_filter == "All Violations":
                matches_status = True
            elif status_filter == "Pending":
                matches_status = violation.get("status_name") == "pending"
            elif status_filter == "Resolved":
                matches_status = violation.get("status_name") == "resolved"

            if matches_search and matches_status:
                filtered.append(violation)

        return filtered

    def get_violation_by_index(self, index):
        """Get violation by index"""
        if 0 <= index < len(self.violations):
            return self.violations[index]
        return None

    def get_violation_for_edit(self, violation_id):
        """Get violation data for editing"""
        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("""
                SELECT v.id as violation_id, v.vehicle_number, 
                       vt.violation_name, v.location, 
                       DATE_FORMAT(v.violation_date, '%Y-%m-%d') as violation_date,
                       TIME_FORMAT(v.violation_time, '%H:%i') as violation_time,
                       v.fine_amount, s.status_name
                FROM violations v
                JOIN violation_types vt ON v.violation_type_id = vt.id
                JOIN status s ON v.status_id = s.id
                WHERE v.id = %s
            """, (violation_id,))

            violation = cursor.fetchone()
            conn.close()
            return violation
        except Error as e:
            print(f"Error getting violation: {e}")
            return None


    def get_recent_violations(self, limit=5):
        """Get recent violations for dashboard"""
        if not self.violations:
            return []

        recent = self.violations[-limit:] if len(self.violations) > limit else self.violations
        return list(reversed(recent))

    def get_violation_counts_by_type(self):
        """Get violation counts by type for pie chart"""
        violation_counts = {}
        for violation in self.violations:
            violation_type = violation["violation_name"]
            violation_counts[violation_type] = violation_counts.get(violation_type, 0) + 1
        return violation_counts

    def search_and_filter(self, search_text="", status_filter="All Violations"):
        """Search and filter violations - pure data logic"""
        filtered = []
        search_lower = search_text.lower()

        for violation in self.violations:
            # Search matching
            matches_search = True
            if search_text:
                matches_search = (
                        search_lower in violation["vehicle_number"].lower() or
                        search_lower in violation["violation_name"].lower() or
                        search_lower in violation["location"].lower() or
                        search_lower in violation["violation_date"].lower()
                )

            # Status filtering
            matches_status = False
            if status_filter == "All Violations":
                matches_status = True
            elif status_filter == "Pending":
                matches_status = violation.get("status_name") == "pending"
            elif status_filter == "Resolved":
                matches_status = violation.get("status_name") == "resolved"

            if matches_search and matches_status:
                filtered.append(violation)

        return filtered

    def get_violation_by_index(self, index):
        """Get violation by index"""
        if 0 <= index < len(self.violations):
            return self.violations[index]
        return None

    def get_violation_by_id(self, violation_id):
        """Find violation by ID"""
        for violation in self.violations:
            if violation.get("violation_id") == violation_id:
                return violation
        return None