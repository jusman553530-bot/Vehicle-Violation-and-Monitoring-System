# models/user_model.py
from .database import get_connection
from mysql.connector import Error


class UserModel:
    def __init__(self):
        pass

    def load_all(self):
        """Load all users (except admin if needed)"""
        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("""
                           SELECT u.id, u.name, u.username, u.email, u.role, s.status_name
                           FROM users u
                                    JOIN status s ON u.status_id = s.id
                           ORDER BY u.created_at DESC
                           """)

            self.users = cursor.fetchall()
            conn.close()
            return self.users

        except Error as e:
            print(f"Error loading users: {e}")
            return []

    def get_current_user(self, username):
        """Get user with password - for Admin.py compatibility"""
        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("""
                SELECT u.id, u.name, u.username, u.email, 
                       u.password, u.role, s.status_name
                FROM users u
                JOIN status s ON u.status_id = s.id
                WHERE username = %s
            """, (username,))

            user = cursor.fetchone()
            conn.close()
            return user

        except Error as e:
            print(f"Error in get_current_user: {e}")
            return None

    def get_current_user_info(self, userfname):
        """Get complete user info including ID"""
        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("""
                SELECT u.id, u.name, u.username, u.email, u.role, s.status_name
                FROM users u
                JOIN status s ON u.status_id = s.id
                WHERE username = %s
            """, (username,))

            user = cursor.fetchone()
            conn.close()
            return user
        except Error as e:
            print(f"Error getting user info: {e}")
            return None

    def update_user_profile(self, username, name, password=None):
        """Update user profile in database"""
        try:
            conn = get_connection()
            cursor = conn.cursor()

            if password:
                cursor.execute("""
                    UPDATE users 
                    SET name = %s, password = %s 
                    WHERE username = %s
                """, (name, password, username))
            else:
                cursor.execute("""
                    UPDATE users 
                    SET name = %s 
                    WHERE username = %s
                """, (name, username))

            conn.commit()
            conn.close()
            return True, "Profile updated successfully!"
        except Error as e:
            return False, f"Database error: {str(e)}"

    def update_account(self, username, name, password=None):
        """Update user account information"""
        try:
            conn = get_connection()
            cursor = conn.cursor()

            if password:
                cursor.execute("""
                               UPDATE users
                               SET name     = %s,
                                   password = %s
                               WHERE username = %s
                               """, (name, password, username))
            else:
                cursor.execute("""
                               UPDATE users
                               SET name = %s
                               WHERE username = %s
                               """, (name, username))

            conn.commit()
            conn.close()

            return True, "Account updated successfully!"

        except Error as e:
            return False, f"Database error: {str(e)}"

    def create_user(self, user_data, admin_id=None, admin_name="System"):
        """Create a new user"""
        try:
            conn = get_connection()
            cursor = conn.cursor()

            # Check if username exists
            cursor.execute("SELECT id FROM users WHERE username = %s", (user_data["username"],))
            if cursor.fetchone():
                return False, "Username already exists"

            # Check if email exists
            cursor.execute("SELECT id FROM users WHERE email = %s", (user_data["email"],))
            if cursor.fetchone():
                return False, "Email already registered"

            # Get active status ID
            cursor.execute("SELECT id FROM status WHERE status_name = 'active'")
            status_result = cursor.fetchone()
            if not status_result:
                return False, "Active status not found"
            status_id = status_result[0]

            # Insert user
            cursor.execute("""
                           INSERT INTO users (name, username, email, password, role, status_id)
                           VALUES (%s, %s, %s, %s, %s, %s)
                           """, (
                               user_data["name"],
                               user_data["username"],
                               user_data["email"],
                               user_data["password"],
                               user_data["role"],
                               status_id
                           ))

            user_id = cursor.lastrowid

            # Log activity
            if admin_id:
                cursor.execute("""
                               INSERT INTO activity_logs (user_id, user_name, action, details)
                               VALUES (%s, %s, %s, %s)
                               """, (
                                   admin_id,
                                   admin_name,
                                   "Created User",
                                   f"Created new user: {user_data['name']} ({user_data['email']})"
                               ))

            conn.commit()
            conn.close()

            # Refresh local data
            self.load_all()

            return True, f"User '{user_data['name']}' created successfully!"

        except Error as e:
            return False, f"Database error: {str(e)}"

    def update_user(self, user_id, user_data, admin_id=None, admin_name="System"):
        """Update existing user"""
        try:
            conn = get_connection()
            cursor = conn.cursor()

            cursor.execute("""
                           UPDATE users
                           SET name  = %s,
                               email = %s,
                               role  = %s
                           WHERE id = %s
                           """, (
                               user_data["name"],
                               user_data["email"],
                               user_data["role"],
                               user_id
                           ))

            # Log activity
            if admin_id:
                cursor.execute("""
                               INSERT INTO activity_logs (user_id, user_name, action, details)
                               VALUES (%s, %s, %s, %s)
                               """, (
                                   admin_id,
                                   admin_name,
                                   "Updated User",
                                   f"Updated user: {user_data['name']} ({user_data['email']})"
                               ))

            conn.commit()
            conn.close()

            # Refresh data
            self.load_all()

            return True, "User updated successfully!"

        except Error as e:
            return False, f"Database error: {str(e)}"

    def toggle_status(self, user_id, current_status, admin_id=None, admin_name="System"):
        """Toggle user status between active/inactive"""
        try:
            conn = get_connection()
            cursor = conn.cursor()

            new_status = "inactive" if current_status == "active" else "active"

            # Get new status ID
            cursor.execute("SELECT id FROM status WHERE status_name = %s", (new_status,))
            status_result = cursor.fetchone()
            if not status_result:
                return False, f"Status '{new_status}' not found"
            status_id = status_result[0]

            # Get user details for logging
            cursor.execute("SELECT name FROM users WHERE id = %s", (user_id,))
            user_result = cursor.fetchone()
            if not user_result:
                return False, "User not found"
            user_name = user_result[0]

            # Update status
            cursor.execute("UPDATE users SET status_id = %s WHERE id = %s",
                           (status_id, user_id))

            # Log activity
            if admin_id:
                cursor.execute("""
                               INSERT INTO activity_logs (user_id, user_name, action, details)
                               VALUES (%s, %s, %s, %s)
                               """, (
                                   admin_id,
                                   admin_name,
                                   "Updated User",
                                   f"Changed status for {user_name} to {new_status}"
                               ))

            conn.commit()
            conn.close()

            # Refresh data
            self.load_all()

            return True, f"User status changed to {new_status}!"

        except Error as e:
            return False, f"Database error: {str(e)}"

    def delete_user(self, user_id, admin_id=None, admin_name="System"):
        """Delete a user"""
        try:
            conn = get_connection()
            cursor = conn.cursor()

            # Get user details for logging
            cursor.execute("SELECT name, email FROM users WHERE id = %s", (user_id,))
            user_result = cursor.fetchone()
            if not user_result:
                return False, "User not found"
            user_name, user_email = user_result

            # Log activity BEFORE deleting
            if admin_id:
                cursor.execute("""
                               INSERT INTO activity_logs (user_id, user_name, action, details)
                               VALUES (%s, %s, %s, %s)
                               """, (
                                   admin_id,
                                   admin_name,
                                   "Deleted User",
                                   f"Deleted user: {user_name} ({user_email})"
                               ))

            # Delete user
            cursor.execute("DELETE FROM users WHERE id = %s", (user_id,))

            conn.commit()
            conn.close()

            # Refresh data
            self.load_all()

            return True, f"User '{user_name}' deleted successfully!"

        except Error as e:
            return False, f"Database error: {str(e)}"

    def authenticate_staff(self, username, password):
        """Authenticate staff user"""
        try:
            conn = get_connection()
            cursor = conn.cursor(dictionary=True)

            cursor.execute("""
                SELECT u.id, u.name, u.username, u.email, u.password, u.role, s.status_name
                FROM users u
                JOIN status s ON u.status_id = s.id
                WHERE u.username = %s
                AND u.password = %s
                AND u.role = 'staff'
            """, (username, password))

            user = cursor.fetchone()
            conn.close()
            return user

        except Exception as e:
            print(f"Authentication error: {e}")
            return None
