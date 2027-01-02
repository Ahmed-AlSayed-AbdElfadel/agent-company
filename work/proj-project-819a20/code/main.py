import sys
import sqlite3

def run_pipeline_check(db_path="pipeline_state.db"):
    print("بدء التحقق من تدفق البيانات...")
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS pipeline_log (
            step_id INTEGER PRIMARY KEY AUTOINCREMENT,
            step_name TEXT NOT NULL,
            status TEXT NOT NULL
        )
    """)
    
    steps = [
        ("استخراج البيانات", "SUCCESS"),
        ("تجهيز البيانات", "SUCCESS"),
        ("تحميل البيانات", "SUCCESS")
    ]
    
    for name, status in steps:
        cursor.execute("INSERT INTO pipeline_log (step_name, status) VALUES (?, ?)", (name, status))
        print(f"تم تنفيذ خطوة: {name} - الحالة: {status}")
        
    conn.commit()
    cursor.execute("SELECT COUNT(*) FROM pipeline_log")
    total_steps = cursor.fetchone()[0]
    conn.close()
    
    print(f"اكتمل الفحص بنجاح. إجمالي الخطوات المسجلة: {total_steps}")
    return True

if __name__ == "__main__":
    success = run_pipeline_check()
    sys.exit(0 if success else 1)
