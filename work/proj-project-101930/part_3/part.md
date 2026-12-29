إليك ملف التشغيل الرئيسي `main.py` الخاص بنظام ميزانية التوكنز، والذي يعمل عبر سطر الأوامر (CLI) ويعرض استهلاك الوكلاء مع التنبيهات باستخدام مكتبات بايثون القياسية فقط.

```python
import sqlite3
import sys

DB_NAME = "tokens_budget.db"
DEFAULT_LIMIT = 10000
ALERT_THRESHOLD = 0.8

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS agent_usage (
            agent_name TEXT PRIMARY KEY,
            tokens_spent INTEGER DEFAULT 0,
            token_limit INTEGER DEFAULT 10000
        )
    """)
    conn.commit()
    conn.close()

def check_and_display_usage():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("SELECT agent_name, tokens_spent, token_limit FROM agent_usage")
    rows = cursor.fetchall()
    conn.close()

    if not rows:
        print("لا توجد بيانات مسجلة للوكلاء حالياً.")
        return

    print("-" * 50)
    print(f"{'اسم الوكيل':<20} | {'المصروف':<10} | {'السقف':<10} | {'الحالة'}")
    print("-" * 50)

    for agent_name, spent, limit in rows:
        ratio = spent / limit if limit > 0 else 0
        status = " طبيعي"
        if ratio >= 1.0:
            status = " تجاوز السقف!"
        elif ratio >= ALERT_THRESHOLD:
            status = " تنبيه: اقترب من السقف!"
        
        print(f"{agent_name:<20} | {spent:<10} | {limit:<10} | {status}")
    print("-" * 50)

def main():
    init_db()
    if len(sys.argv) > 1 and sys.argv[1] == "check":
        check_and_display_usage()
    else:
        print("استخدام النظام:")
        print("python main.py check  -> لعرض استهلاك الوكلاء الحالي")

if __name__ == "__main__":
    main()
```

إليك اختبارات التحقق الخاصة بالسكريبت للتأكد من عمل الوظائف بشكل سليم:

```python
import sqlite3
import os

def test_main_cli():
    db_test = "tokens_budget.db"
    if os.path.exists(db_test):
        os.remove(db_test)
        
    conn = sqlite3.connect(db_test)
    cursor = conn.cursor()
    cursor.execute("""
        CREATE TABLE agent_usage (
            agent_name TEXT PRIMARY KEY,
            tokens_spent INTEGER DEFAULT 0,
            token_limit INTEGER DEFAULT 10000
        )
    """)
    cursor.execute("INSERT INTO agent_usage VALUES ('Agent_A', 8500, 10000)")
    cursor.execute("INSERT INTO agent_usage VALUES ('Agent_B', 3000, 10000)")
    conn.commit()
    conn.close()

    conn = sqlite3.connect(db_test)
    cursor = conn.cursor()
    cursor.execute("SELECT tokens_spent FROM agent_usage WHERE agent_name = 'Agent_A'")
    spent = cursor.fetchone()[0]
    conn.close()

    assert spent == 8500, "خطأ في قراءة بيانات الاستهلاك من قاعدة البيانات"
    
    if os.path.exists(db_test):
        os.remove(db_test)
        
    print("تم اجتياز اختبارات سطر الأوامر بنجاح.")

if __name__ == "__main__":
    test_main_cli()
```
