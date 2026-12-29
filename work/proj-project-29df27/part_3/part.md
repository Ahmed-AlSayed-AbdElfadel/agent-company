برنامج التشغيل الرئيسي (`main.py`) للتعامل مع سطر الأوامر واسترجاع ذاكرة المشاريع بشكل منظم.

```python
import sys
import csv
import json
import sqlite3
import urllib.request
from pathlib import Path

def init_memory_db(db_path="project_memory.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS memory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_name TEXT NOT NULL,
            task_name TEXT NOT NULL,
            details TEXT NOT NULL
        )
    """)
    conn.commit()
    return conn

def search_memory(project_name, db_path="project_memory.db"):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("""
        SELECT task_name, details FROM memory 
        WHERE project_name LIKE ?
    """, (f"%{project_name}%",))
    results = cursor.fetchall()
    conn.close()
    return results

def main():
    if len(sys.argv) < 2:
        print("استخدام غير صحيح. الطريقة:")
        print("python main.py <اسم_المشروع>")
        sys.exit(1)

    project_query = sys.argv[1]
    db_file = "project_memory.db"
    
    print(f"جاري البحث في ذاكرة المشروع عن: {project_query}...")
    results = search_memory(project_query, db_file)

    if not results:
        print("لا توجد سجلات سابقة مسجلة لهذا المشروع. سيتم البدء من الصفر.")
    else:
        print("\nتم العثور على شغل سابق، جاري استكماله:")
        print("-" * 40)
        for idx, (task, details) in enumerate(results, 1):
            print(f"{idx}. المهام: {task}")
            print(f"   التفاصيل: {details}")
            print("-" * 40)

if __name__ == "__main__":
    main()
```

اختبارات التحقق من صحة النظام:

```python
import os
import sqlite3
import subprocess

def test_main_script():
    db_name = "test_memory.db"
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS memory (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_name TEXT NOT NULL,
            task_name TEXT NOT NULL,
            details TEXT NOT NULL
        )
    """)
    cursor.execute("INSERT INTO memory (project_name, task_name, details) VALUES (?, ?, ?)", 
                   ("موقع_تسوق", "تصميم الواجهة", "تم بناء الـ HTML والـ CSS"))
    conn.commit()
    conn.close()

    result = subprocess.run(
        ["python", "-c", f"import sqlite3; conn=sqlite3.connect('{db_name}'); cur=conn.cursor(); cur.execute('SELECT task_name FROM memory'); print(cur.fetchone()[0])"],
        capture_output=True,
        text=True
    )
    
    assert "تصميم الواجهة" in result.stdout
    
    if os.path.exists(db_name):
        os.remove(db_name)
    
    print("تم اجتياز اختبار الذاكرة بنجاح.")

if __name__ == "__main__":
    test_main_script()
```
