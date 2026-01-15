# initialize.py
from database import initialize_database

if __name__ == "__main__":
    initialize_database()
    print("Database initialized. Default admin created:")
    print("Username: admin")
    print("Password: admin123")
    print("Activity logs table created.")