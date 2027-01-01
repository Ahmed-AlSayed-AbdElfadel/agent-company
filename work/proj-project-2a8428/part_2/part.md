```python
import sqlite3
import sys

DB_NAME = "office_board.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS chairs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            status TEXT NOT NULL,
            last_work TEXT NOT NULL,
            last_result TEXT NOT NULL
        )
    """)
    cursor.execute("SELECT COUNT(*) FROM chairs")
    if cursor.fetchone()[0] == 0:
        cursor.executemany("INSERT INTO chairs (name, status, last_work, last_result) VALUES (?, ?, ?, ?)", [
            ("كرسي 1", "مشغول", "تطوير واجهة الموبايل", "نجاح جزئي"),
            ("كرسي 2", "متاح", "اختبارات الأداء", "نجاح تام"),
            ("كرسي 3", "صيانة", "تحديث النظام", "قيد المراجعة")
        ])
        conn.commit()
    conn.close()

def main():
    init_db()
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT name, status, last_work, last_result FROM chairs")
    rows = cursor.fetchall()
    conn.close()

    print("=" * 65)
    print(f"{'اسم الكرسي':<15} | {'الحالة':<10} | {'آخر شغله':<20} | {'النتيجة':<10}")
    print("-" * 65)
    for row in rows:
        print(f"{row[0]:<15} | {row[1]:<10} | {row[2]:<20} | {row[3]:<10}")
    print("=" * 65)

if __name__ == "__main__":
    main()
```

```python
import unittest
import sqlite3
import os
import subprocess

class TestOfficeBoardCLI(unittest.TestCase):
    def test_main_execution(self):
        result = subprocess.run([sys.executable, "-c", "import main; main.init_db()"], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0)
        
        conn = sqlite3.connect("office_board.db")
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM chairs")
        count = cursor.fetchone()[0]
        conn.close()
        self.assertGreater(count, 0)

if __name__ == "__main__":
    import sys
    unittest.main()
```
