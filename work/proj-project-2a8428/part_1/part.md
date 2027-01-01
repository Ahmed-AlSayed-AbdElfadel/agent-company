```python
import sqlite3
from typing import Dict, List, Any

class ChairDataStructure:
    def __init__(self, db_name: str = ":memory:"):
        self.conn = sqlite3.connect(db_name)
        self.cursor = self.conn.cursor()
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS chairs (
                chair_id TEXT PRIMARY KEY,
                status TEXT NOT NULL,
                last_task TEXT,
                last_result TEXT
            )
        """)
        self.conn.commit()

    def initialize_chairs(self, data: List[Dict[str, str]]) -> None:
        for c in data:
            self.cursor.execute(
                "INSERT OR REPLACE INTO chairs VALUES (?, ?, ?, ?)",
                (c['chair_id'], c['status'], c.get('last_task'), c.get('last_result'))
            )
        self.conn.commit()

    def get_all_chairs(self) -> List[Dict[str, Any]]:
        self.cursor.execute("SELECT chair_id, status, last_task, last_result FROM chairs")
        return [{"chair_id": r[0], "status": r[1], "last_task": r[2], "last_result": r[3]} for r in self.cursor.fetchall()]

    def close(self) -> None:
        self.conn.close()

if __name__ == "__main__":
    db = ChairDataStructure()
    db.initialize_chairs([{"chair_id": "C1", "status": "متاح", "last_task": "فحص", "last_result": "تم"}])
    print(db.get_all_chairs())
    db.close()
```

```python
from __main__ import ChairDataStructure

def test_chair_structure():
    db = ChairDataStructure()
    sample = [{"chair_id": "A1", "status": "مشغول", "last_task": "تحديث", "last_result": "نجاح"}]
    db.initialize_chairs(sample)
    result = db.get_all_chairs()
    assert len(result) == 1
    assert result[0]["chair_id"] == "A1"
    assert result[0]["status"] == "مشغول"
    assert result[0]["last_task"] == "تحديث"
    assert result[0]["last_result"] == "نجاح"
    db.close()
    print("تم اجتياز اختبارات الوحدة بنجاح.")

if __name__ == "__main__":
    test_chair_structure()
```
