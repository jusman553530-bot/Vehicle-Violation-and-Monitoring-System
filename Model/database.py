import mysql.connector
from mysql.connector import Error


def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="",
        database="vehiclesystem_accounts"
    )


def initialize_database():
    """Create tables with minimal columns as specified"""
    conn = None
    try:
        conn = get_connection()
        cursor = conn.cursor()

        print("Creating status table...")
        # Status table with ONLY id and status_name
        cursor.execute("""
                       CREATE TABLE IF NOT EXISTS status
                       (
                           id
                           INT
                           AUTO_INCREMENT
                           PRIMARY
                           KEY,
                           status_name
                           VARCHAR
                       (
                           20
                       ) UNIQUE NOT NULL
                           )
                       """)

        print("Creating violation_types table...")
        # Violation types table with ONLY id and violation_name
        cursor.execute("""
                       CREATE TABLE IF NOT EXISTS violation_types
                       (
                           id
                           INT
                           AUTO_INCREMENT
                           PRIMARY
                           KEY,
                           violation_name
                           VARCHAR
                       (
                           100
                       ) UNIQUE NOT NULL
                           )
                       """)

        print("Creating users table...")
        cursor.execute("""
                       CREATE TABLE IF NOT EXISTS users
                       (
                           id
                           INT
                           AUTO_INCREMENT
                           PRIMARY
                           KEY,
                           name
                           VARCHAR
                       (
                           100
                       ) NOT NULL,
                           username VARCHAR
                       (
                           50
                       ) UNIQUE NOT NULL,
                           email VARCHAR
                       (
                           100
                       ) UNIQUE,
                           password VARCHAR
                       (
                           100
                       ) NOT NULL,
                           role VARCHAR
                       (
                           20
                       ) NOT NULL,
                           status_id INT NOT NULL,
                           created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                           FOREIGN KEY
                       (
                           status_id
                       ) REFERENCES status
                       (
                           id
                       )
                           )
                       """)

        print("Creating violations table...")
        cursor.execute("""
                       CREATE TABLE IF NOT EXISTS violations
                       (
                           id
                           INT
                           AUTO_INCREMENT
                           PRIMARY
                           KEY,
                           vehicle_number
                           VARCHAR
                       (
                           20
                       ) NOT NULL,
                           violation_type_id INT NOT NULL,
                           location VARCHAR
                       (
                           200
                       ) NOT NULL,
                           violation_date DATE NOT NULL,
                           violation_time TIME NOT NULL,
                           fine_amount DECIMAL
                       (
                           10,
                           2
                       ) NOT NULL,
                           status_id INT NOT NULL,
                           registered_by_user_id INT,
                           notes TEXT,
                           created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                           FOREIGN KEY
                       (
                           violation_type_id
                       ) REFERENCES violation_types
                       (
                           id
                       ),
                           FOREIGN KEY
                       (
                           status_id
                       ) REFERENCES status
                       (
                           id
                       ),
                           FOREIGN KEY
                       (
                           registered_by_user_id
                       ) REFERENCES users
                       (
                           id
                       )
                           )
                       """)

        print("Creating activity_logs table...")
        cursor.execute("""
                       CREATE TABLE IF NOT EXISTS activity_logs
                       (
                           id
                           INT
                           AUTO_INCREMENT
                           PRIMARY
                           KEY,
                           user_id
                           INT,
                           user_name
                           VARCHAR
                       (
                           100
                       ) NOT NULL,
                           action VARCHAR
                       (
                           50
                       ) NOT NULL,
                           details TEXT,
                           timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                           FOREIGN KEY
                       (
                           user_id
                       ) REFERENCES users
                       (
                           id
                       )
                           )
                       """)

        print("Inserting default data...")

        # Insert status types - ONLY the 4 you specified
        cursor.execute("""
                       INSERT
                       IGNORE INTO status (status_name) 
            VALUES 
            ('active'),
            ('inactive'),
            ('pending'),
            ('resolved')
                       """)

        # Insert violation types - ONLY the 7 you specified
        cursor.execute("""
                       INSERT
                       IGNORE INTO violation_types (violation_name) 
            VALUES 
            ('Reckless Driving'),
            ('D.U.I'),
            ('Speeding'),
            ('No Seatbelt'),
            ('Running Red Lights'),
            ('Illegal Parking'),
            ('Others')
                       """)

        # Get active status ID and insert default admin
        cursor.execute("SELECT id FROM status WHERE status_name = 'active'")
        active_status = cursor.fetchone()

        if active_status:
            active_status_id = active_status[0]
            cursor.execute("""
                           INSERT
                           IGNORE INTO users (name, username, email, password, role, status_id) 
                VALUES ('Admin User', 'admin', 'admin@system.com', 'admin123', 'admin',
                           %s
                           )
                           """, (active_status_id,))

        conn.commit()
        print("✅ Database initialized successfully!")
        print("   - status table: id, status_name (4 rows)")
        print("   - violation_types table: id, violation_name (7 rows)")
        print("   - Other tables created with proper foreign keys")

    except Error as e:
        print(f"❌ Error: {e}")
    finally:
        if conn and conn.is_connected():
            cursor.close()
            conn.close()
