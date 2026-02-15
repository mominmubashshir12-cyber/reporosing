
import sqlite3
import os
import hashlib

DB_PATH = r"c:\Users\USER\drug_repurposing_ai\data\drug_repur_ai_v3.db"

def init_manual():
    print(f"DTOOL: Initializing {DB_PATH}")
    
    # Ensure dir
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    
    # Delete if exists
    if os.path.exists(DB_PATH):
        try:
            os.remove(DB_PATH)
            print("DTOOL: Deleted old DB")
        except:
            print("DTOOL: Could not delete, trying to overwrite")

    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    
    # Create Users
    c.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            username VARCHAR NOT NULL UNIQUE,
            password_hash VARCHAR NOT NULL,
            created_at DATETIME
        )
    ''')
    
    # Create History
    c.execute('''
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY,
            user_id INTEGER,
            drug_name VARCHAR NOT NULL,
            timestamp DATETIME,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')
    
    # Create Favorites
    c.execute('''
        CREATE TABLE IF NOT EXISTS favorites (
            id INTEGER PRIMARY KEY,
            user_id INTEGER,
            drug_name VARCHAR NOT NULL,
            disease_name VARCHAR NOT NULL,
            confidence_score FLOAT,
            timestamp DATETIME,
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    ''')
    
    # Admin User
    pw_hash = hashlib.sha256("admin123".encode()).hexdigest()
    try:
        c.execute("INSERT INTO users (username, password_hash) VALUES (?, ?)", ('admin', pw_hash))
        print("DTOOL: Admin user created")
    except sqlite3.IntegrityError:
        print("DTOOL: Admin exists")
        
    conn.commit()
    conn.close()
    print("DTOOL: SUCCESS_MANUAL_INIT")

if __name__ == "__main__":
    init_manual()
