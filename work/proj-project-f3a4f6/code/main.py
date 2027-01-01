import sys
import hashlib
import sqlite3
import json
from datetime import datetime

def calculate_fingerprint(request_data):
    if isinstance(request_data, dict):
        normalized = json.dumps(request_data, sort_keys=True)
    else:
        normalized = str(request_data)
    return hashlib.sha256(normalized.encode('utf-8')).hexdigest()

def init_db(db_name="requests_cache.db"):
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS processed_requests (
            fingerprint TEXT PRIMARY KEY,
            timestamp TEXT,
            status TEXT
        )
    ''')
    conn.commit()
    conn.close()

def check_and_store_request(request_text, db_name="requests_cache.db"):
    fp = calculate_fingerprint(request_text)
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    
    cursor.execute("SELECT timestamp, status FROM processed_requests WHERE fingerprint = ?", (fp,))
    row = cursor.fetchone()
    
    if row:
        conn.close()
        return "DUPLICATE", fp, row[0]
    else:
        current_time = datetime.now().isoformat()
        cursor.execute("INSERT INTO processed_requests (fingerprint, timestamp, status) VALUES (?, ?, ?)",
                       (fp, current_time, "SUCCESS"))
        conn.commit()
        conn.close()
        return "NEW", fp, current_time

def main():
    if len(sys.argv) < 2:
        print("استخدام غير صحيح. مثال:")
        print("python main.py \"طلب تحليل البيانات رقم 1\"")
        sys.exit(1)
        
    request_content = sys.argv[1]
    init_db()
    
    status, fp, time_info = check_and_store_request(request_content)
    
    print(f"بصمة الطلب: {fp}")
    if status == "DUPLICATE":
        print(f"تنبيه: هذا الطلب مكرر! تم تنفيذه مسبقًا بتاريخ: {time_info}")
    else:
        print(f"نجاح: هذا الطلب جديد وتمت معالجته وتسجيله بنجاح في: {time_info}")

if __name__ == "__main__":
    main()
