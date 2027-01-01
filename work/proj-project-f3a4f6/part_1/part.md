إليك خوارزمية فحص التكرار باستخدام مكتبات بايثون القياسية وقاعدة بيانات SQLite لحفظ البصمات ومنع التكرار تمامًا:

```python
import hashlib
import sqlite3

class RequestDeduplication:
    def __init__(self, db_path=":memory:"):
        self.conn = sqlite3.connect(db_path)
        self.cursor = self.conn.cursor()
        self.cursor.execute("""
            CREATE TABLE IF NOT EXISTS requests (
                hash_key TEXT PRIMARY KEY
            )
        """)
        self.conn.commit()

    def compute_hash(self, text: str) -> str:
        normalized_text = text.strip().lower()
        return hashlib.sha256(normalized_text.encode("utf-8")).hexdigest()

    def is_duplicate(self, text: str) -> bool:
        req_hash = self.compute_hash(text)
        self.cursor.execute("SELECT 1 FROM requests WHERE hash_key = ?", (req_hash,))
        exists = self.cursor.fetchone()
        
        if exists:
            return True
        
        self.cursor.execute("INSERT INTO requests (hash_key) VALUES (?)", (req_hash,))
        self.conn.commit()
        return False

    def close(self):
        self.conn.close()
```

اختبارات التحقق من صحة المعايير:

```python
if __name__ == "__main__":
    dedup = RequestDeduplication()
    
    req1 = "  طلب تصميم واجهة مستخدم  "
    req2 = "طلب تصميم واجهة مستخدم"
    req3 = "طلب مختلف تماماً"
    
    assert dedup.compute_hash(req1) == dedup.compute_hash(req2)
    
    assert dedup.is_duplicate(req1) == False
    
    assert dedup.is_duplicate(req2) == True
    
    assert dedup.is_duplicate(req3) == False
    
    dedup.close()
    print("تم اجتياز جميع اختبارات منع التكرار بنجاح.")
```
