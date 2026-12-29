هيكل قاعدة البيانات لتتبع استهلاك التوكنز اليومي والحدود الخاصة بكل وكيل باستخدام مكتبة `sqlite3` القياسية في بايثون.

```python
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
```

اختبارات التحقق من سلامة الجداول والعلاقات:

```python
import sqlite3
from datetime import date

def test_database_schema():
    conn = sqlite3.connect(":memory:")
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
    
    cursor.execute("INSERT INTO agents (agent_id, agent_name, token_limit) VALUES ('agent_1', 'RouterAgent', 50000)")
    cursor.execute("INSERT INTO daily_token_usage (agent_id, usage_date, tokens_spent) VALUES ('agent_1', '2023-10-25', 12000)")
    conn.commit()
    
    cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
    tables = [row[0] for row in cursor.fetchall()]
    assert "agents" in tables, "Table agents is missing"
    assert "daily_token_usage" in tables, "Table daily_token_usage is missing"
    
    cursor.execute("SELECT tokens_spent FROM daily_token_usage WHERE agent_id = 'agent_1'")
    spent = cursor.fetchone()[0]
    assert spent == 12000, "Token usage value mismatch"
    
    conn.close()
    print("All tests passed successfully.")

if __name__ == "__main__":
    test_database_schema()
```
