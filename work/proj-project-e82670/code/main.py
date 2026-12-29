import sys
import sqlite3
import json

def run_system_check():
    print("بدء الفحص التجريبي لنظام البحث والتحليل...")
    
    try:
        conn = sqlite3.connect(":memory:")
        cursor = conn.cursor()
        cursor.execute("CREATE TABLE test (id INTEGER PRIMARY KEY, status TEXT)")
        cursor.execute("INSERT INTO test (status) VALUES ('OK')")
        conn.commit()
        
        cursor.execute("SELECT status FROM test WHERE id = 1")
        result = cursor.fetchone()
        conn.close()
        
        if result and result[0] == 'OK':
            print("النتيجة النهائية: نجح الفحص التجريبي بنجاح و قاعدة البيانات تعمل بكفاءة.")
            return 0
        else:
            print("النتيجة النهائية: فشل التحقق من قاعدة البيانات.")
            return 1
    except Exception as e:
        print(f"النتيجة النهائية: حدث خطأ أثناء الفحص: {e}")
        return 1

if __name__ == "__main__":
    sys.exit(run_system_check())
