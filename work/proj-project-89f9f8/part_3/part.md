```python
import urllib.request
import urllib.parse
import sqlite3
import sys

def send_telegram_alert(token, chat_id, message):
    if not token or not chat_id:
        return True
    url = f"https://api.telegram.org/bot{token}/sendMessage"
    data = urllib.parse.urlencode({"chat_id": chat_id, "text": message}).encode("utf-8")
    try:
        req = urllib.request.Request(url, data=data, method="POST")
        with urllib.request.urlopen(req, timeout=5) as response:
            return response.status == 200
    except Exception:
        return False

def update_part_status(db_path, part_id, new_status, token="test_token", chat_id="12345"):
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("CREATE TABLE IF NOT EXISTS parts (id INTEGER PRIMARY KEY, name TEXT, status TEXT)")
        cursor.execute("SELECT status, name FROM parts WHERE id = ?", (part_id,))
        row = cursor.fetchone()
        if not row:
            conn.close()
            return False
        cursor.execute("UPDATE parts SET status = ? WHERE id = ?", (new_status, part_id))
        conn.commit()
        if new_status in ("مكتمل", "مرفوض"):
            msg = f"تنبيه تسليم: الجزء (ID: {part_id}) أصبحت حالته: {new_status}"
            send_telegram_alert(token, chat_id, msg)
        conn.close()
        return True
    except Exception:
        return False

if __name__ == "__main__":
    db = ":memory:"
    conn = sqlite3.connect(db)
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE parts (id INTEGER PRIMARY KEY, name TEXT, status TEXT)")
    cursor.execute("INSERT INTO parts (id, name, status) VALUES (1, 'واجهة المستخدم', 'قيد العمل')")
    conn.commit()
    conn.close()
    result = update_part_status(db, 1, "مكتمل")
    print(f"نتيجة التشغيل التجريبي لتحديث الحالة: {result}")
```

```python
import sqlite3

def run_tests():
    db = ":memory:"
    conn = sqlite3.connect(db)
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE parts (id INTEGER PRIMARY KEY, name TEXT, status TEXT)")
    cursor.execute("INSERT INTO parts (id, name, status) VALUES (1, 'اختبار', 'قيد العمل')")
    conn.commit()
    conn.close()
    
    assert update_part_status(db, 1, "مكتمل") == True
    assert update_part_status(db, 1, "مرفوض") == True
    assert update_part_status(db, 99, "مكتمل") == False
    print("تم اجتياز جميع الاختبارات بنجاح.")

if __name__ == "__main__":
    run_tests()
```
