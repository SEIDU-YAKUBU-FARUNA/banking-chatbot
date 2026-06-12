# database.py
import sqlite3

DB_NAME = "banking_chatbot.db"

def init_db():
    """
    Initializes the database with tables for Scam Reports, Bank Media, and Users.
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # 1. Scam Reports Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS scam_reports (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            media_type TEXT NOT NULL,
            sender_identity TEXT NOT NULL,
            message_content TEXT NOT NULL,
            risk_score INTEGER NOT NULL,
            risk_level TEXT NOT NULL
        )
    """)
    
    # 2. Official Bank Media Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS verified_bank_media (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            bank_name TEXT NOT NULL,
            media_type TEXT NOT NULL,
            official_identity TEXT NOT NULL,
            description TEXT
        )
    """)
    
    # 3. NEW: Users & Authentication Table
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL, -- In production, this would be securely hashed
            role TEXT NOT NULL      -- 'user' or 'admin'
        )
    """)
    
    conn.commit()
    conn.close()


# =====================================================================
# AUTHENTICATION & LOOKUPS
# =====================================================================
def get_user(username: str):
    """Fetches a user account record by username."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT username, password, role FROM users WHERE username = ?", (username.strip().lower(),))
    user = cursor.fetchone()
    conn.close()
    if user:
        return {"username": user[0], "password": user[1], "role": user[2]}
    return None

def save_scam_report(media_type: str, identity: str, message: str, score: int, level: str):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        INSERT INTO scam_reports (media_type, sender_identity, message_content, risk_score, risk_level)
        VALUES (?, ?, ?, ?, ?)
    """, (media_type, identity.strip().lower(), message, score, level))
    conn.commit()
    conn.close()

def lookup_verification(identity: str) -> str:
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cleaned_query = identity.strip().lower()

    cursor.execute("SELECT bank_name FROM verified_bank_media WHERE official_identity = ?", (cleaned_query,))
    bank_record = cursor.fetchone()
    if bank_record:
        conn.close()
        return f"Verified Official Bank Media ({bank_record[0]})"

    cursor.execute("SELECT risk_level FROM scam_reports WHERE sender_identity = ?", (cleaned_query,))
    scam_record = cursor.fetchone()
    if scam_record:
        conn.close()
        return f"Reported Scam/Fraudulent Media (Flagged as {scam_record[0]})"

    conn.close()
    return "Unverified or Unknown Media (No Record Found)"


# =====================================================================
# NEW: ADMIN DASHBOARD METRICS PIPELINE
# =====================================================================
def get_admin_dashboard_metrics():
    """
    Aggregates statistical metrics across tables for display on the admin panel.
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Calculate key high-level totals
    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM scam_reports")
    total_reports = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM verified_bank_media")
    total_bank_media = cursor.fetchone()[0]
    
    # Calculate counts categorized by severity levels
    cursor.execute("SELECT COUNT(*) FROM scam_reports WHERE risk_level = 'High Risk'")
    high_risk_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM scam_reports WHERE risk_level = 'Medium Risk'")
    medium_risk_count = cursor.fetchone()[0]
    
    cursor.execute("SELECT COUNT(*) FROM scam_reports WHERE risk_level = 'Low Risk'")
    low_risk_count = cursor.fetchone()[0]
    
    conn.close()
    
    return {
        "total_users": total_users,
        "total_reports": total_reports,
        "total_bank_media": total_bank_media,
        "risk_distribution": {
            "High Risk": high_risk_count,
            "Medium Risk": medium_risk_count,
            "Low Risk": low_risk_count
        }
    }


# =====================================================================
# SYSTEM INITIALIZATION SEEDING
# =====================================================================
def seed_initial_data():
    """Pre-populates sample bank data and credential profiles for testing."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # Seed Bank Media Records
    cursor.execute("SELECT COUNT(*) FROM verified_bank_media")
    if cursor.fetchone()[0] == 0:
        sample_media = [
            ("ABC Bank", "website", "https://www.abcbank.com", "Official Web Portal"),
            ("ABC Bank", "phone", "08001234567", "Official Customer Care Line"),
            ("ABC Bank", "email", "support@abcbank.com", "Official Support Email")
        ]
        cursor.executemany("INSERT INTO verified_bank_media (bank_name, media_type, official_identity, description) VALUES (?, ?, ?, ?)", sample_media)
    
    # Seed User Profiles (Usernames: 'customer', 'admin')
    cursor.execute("SELECT COUNT(*) FROM users")
    if cursor.fetchone()[0] == 0:
        sample_users = [
            ("customer", "password123", "user"),
            ("admin", "admin456", "admin")
        ]
        cursor.executemany("INSERT INTO users (username, password, role) VALUES (?, ?, ?)", sample_users)
        
    conn.commit()
    conn.close()


def register_user(username: str, password: str, role: str = "user") -> bool:
    """
    Registers a new account profile into the database.
    Returns True if successful, False if the username already exists.
    """
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cleaned_username = username.strip().lower()
    
    try:
        # Attempt to insert the new user profile
        cursor.execute("""
            INSERT INTO users (username, password, role)
            VALUES (?, ?, ?)
        """, (cleaned_username, password.strip(), role))
        conn.commit()
        success = True
    except sqlite3.IntegrityError:
        # This triggers automatically if the username is already taken (due to our UNIQUE constraint)
        success = False
    finally:
        conn.close()
        
    return success