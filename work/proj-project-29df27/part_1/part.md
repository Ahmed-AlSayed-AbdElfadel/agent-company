إليك كود بايثون متكامل باستخدام مكتبة `sqlite3` القياسية لإنشاء قاعدة بيانات محلية لتخزين ذاكرة المشاريع وملخصاتها، مع جدول مخصص للاسم والملخص، وجاهز للتشغيل فوراً.

```python
import sqlite3
import os

DB_NAME = "project_memory.db"

def init_project_database(db_path=DB_NAME):
    connection = sqlite3.connect(db_path)
    cursor = connection.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS projects (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            project_name TEXT UNIQUE NOT NULL,
            output_summary TEXT NOT NULL,
            updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    connection.commit()
    connection.close()
    return db_path

def save_project_memory(project_name, summary, db_path=DB_NAME):
    connection = sqlite3.connect(db_path)
    cursor = connection.cursor()
    
    cursor.execute('''
        INSERT INTO projects (project_name, output_summary, updated_at)
        VALUES (?, ?, CURRENT_TIMESTAMP)
        ON CONFLICT(project_name) 
        DO UPDATE SET 
            output_summary = excluded.output_summary,
            updated_at = CURRENT_TIMESTAMP
    ''', (project_name, summary))
    
    connection.commit()
    connection.close()

def load_project_memory(project_name, db_path=DB_NAME):
    connection = sqlite3.connect(db_path)
    cursor = connection.cursor()
    
    cursor.execute('''
        SELECT output_summary FROM projects WHERE project_name = ?
    ''', (project_name,))
    
    row = cursor.fetchone()
    connection.close()
    
    if row:
        return row[0]
    return None

if __name__ == "__main__":
    db_file = init_project_database()
    print(f"تم إنشاء قاعدة البيانات بنجاح في الملف: {db_file}")
```

إليك اختبارات التحقق للتأكد من عمل قاعدة البيانات وحفظ واسترجاع البيانات بشكل صحيح:

```python
import os
import sqlite3

def run_tests():
    test_db = "test_memory.db"
    
    if os.path.exists(test_db):
        os.remove(test_db)
        
    init_project_database(test_db)
    
    assert os.path.exists(test_db), "فشل إنشاء ملف قاعدة البيانات"
    
    save_project_memory("مشروب_الطاقة", "الملخص الأول للمشروع", test_db)
    summary = load_project_memory("مشروب_الطاقة", test_db)
    assert summary == "الملخص الأول للمشروع", "فشل استرجاع البيانات بشكل صحيح"
    
    save_project_memory("مشروب_الطاقة", "الملخص المحدث للمشروع", test_db)
    updated_summary = load_project_memory("مشروب_الطاقة", test_db)
    assert updated_summary == "الملخص المحدث للمشروع", "فشل تحديث البيانات بنجاح"
    
    if os.path.exists(test_db):
        os.remove(test_db)
        
    print("اجتازت جميع اختبارات الذاكرة بنجاح!")

if __name__ == "__main__":
    run_tests()
```
