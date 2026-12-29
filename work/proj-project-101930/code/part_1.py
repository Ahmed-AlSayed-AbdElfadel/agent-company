import sqlite3
from datetime import date

def init_db(db_path=":memory:"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS agents (
            agent_id TEXT PRIMARY KEY,
            agent_name TEXT NOT NULL,
            token_limit INTEGER NOT NULL DEFAULT 100000
        )
    """)
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS daily_token_usage (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            agent_id TEXT NOT NULL,
            usage_date TEXT NOT NULL,
            tokens_spent INTEGER NOT NULL DEFAULT 0,
            FOREIGN KEY (agent_id) REFERENCES agents (agent_id),
            UNIQUE(agent_id, usage_date)
        )
    """)
    
    conn.commit()
    return conn

if __name__ == "__main__":
    db = init_db()
    print("Database and tables created successfully.")
    db.close()


import sqlite3
from datetime import date
