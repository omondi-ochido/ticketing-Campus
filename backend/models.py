import sqlite3
from werkzeug.security import generate_password_hash
from flask_login import UserMixin

DB_NAME = "campus_helpdesk.db"

def get_db():
    conn = sqlite3.connect(DB_NAME)
    conn.row_factory = sqlite3.Row
    return conn

class User(UserMixin):
    def __init__(self, id, full_name, email, role, department):
        self.id = id
        self.full_name = full_name
        self.email = email
        self.role = role
        self.department = department

def get_user_by_id(user_id):
    conn = get_db()
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    conn.close()
    if row:
        return User(row["id"], row["full_name"], row["email"], row["role"], row["department"])
    return None

def init_db():
    conn = get_db()
    cursor = conn.cursor()

    # 1. Users table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL DEFAULT 'student',
            department TEXT
        )
    """)

    # 2. Tickets table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tickets (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_code TEXT UNIQUE NOT NULL,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            description TEXT NOT NULL,
            category TEXT NOT NULL,
            location TEXT NOT NULL,
            priority TEXT NOT NULL DEFAULT 'Medium',
            status TEXT NOT NULL DEFAULT 'Open',
            assigned_to TEXT DEFAULT 'Unassigned',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)

    # 3. Comments table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS comments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            message TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (ticket_id) REFERENCES tickets (id),
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    """)

    # 4. Live Campus Services Status table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS campus_services (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            service_name TEXT UNIQUE NOT NULL,
            status TEXT NOT NULL DEFAULT 'Online',
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Seed default Admin & Student accounts if empty
    existing_users = cursor.execute("SELECT COUNT(*) FROM users").fetchone()[0]
    if existing_users == 0:
        users_seed = [
            ("ICT Admin", "admin@campus.ac.ke", generate_password_hash("admin123"), "admin", "ICT Directorate"),
            ("Brian Ochieng", "student@campus.ac.ke", generate_password_hash("student123"), "student", "Computer Science"),
        ]
        cursor.executemany(
            "INSERT INTO users (full_name, email, password_hash, role, department) VALUES (?, ?, ?, ?, ?)",
            users_seed
        )

    # Seed default Campus Services if empty
    existing_services = cursor.execute("SELECT COUNT(*) FROM campus_services").fetchone()[0]
    if existing_services == 0:
        services_seed = [
            ("Campus Wi-Fi (Eduroam)", "Online"),
            ("Student Portal & ERP", "Online"),
            ("ICT Computer Labs Network", "Online"),
            ("Main Library Internet", "Degraded"),
        ]
        cursor.executemany(
            "INSERT INTO campus_services (service_name, status) VALUES (?, ?)",
            services_seed
        )

    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("Database initialized and seeded successfully!")
