import sqlite3
from datetime import datetime

DB_NAME = "rsos_local.db"

def init_db():
    """Initializes local SQLite database and tables securely."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    
    # User memory table to log interaction counts and session tracking
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS user_memory (
            whatsapp_id TEXT PRIMARY KEY,
            session_start TEXT,
            message_count INTEGER DEFAULT 1
        )
    ''')
    
    # Local table for RSOS physical reference centers 
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS reference_centers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            center_name TEXT,
            district TEXT,
            code TEXT
        )
    ''')
    conn.commit()
    conn.close()

def manage_user_session(whatsapp_id: str):
    """Tracks user messaging frequency locally."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    now = datetime.now().isoformat()
    
    cursor.execute("SELECT message_count FROM user_memory WHERE whatsapp_id = ?", (whatsapp_id,))
    row = cursor.fetchone()
    
    if row:
        new_count = row[0] + 1
        cursor.execute("UPDATE user_memory SET message_count = ? WHERE whatsapp_id = ?", (new_count, whatsapp_id))
    else:
        cursor.execute("INSERT INTO user_memory (whatsapp_id, session_start, message_count) VALUES (?, ?, 1)", (whatsapp_id, now))
        
    conn.commit()
    conn.close()

def delete_user_data(whatsapp_id: str):
    """Instantly purges user data locally for privacy compliance."""
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM user_memory WHERE whatsapp_id = ?", (whatsapp_id,))
    conn.commit()
    conn.close()

if __name__ == "__main__":
    init_db()
    print("✅ Secure SQLite database and tables created locally.")