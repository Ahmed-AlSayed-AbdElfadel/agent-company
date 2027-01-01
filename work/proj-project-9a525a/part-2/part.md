```python
import sys
import sqlite3
import json

def check_incomplete_orders(db_path="orders.db"):
    try:
        conn = sqlite3.connect(db_path)
        cursor = conn.cursor()
        cursor.execute("CREATE TABLE IF NOT EXISTS orders (id INTEGER PRIMARY KEY, status TEXT, details TEXT)")
        cursor.execute("SELECT id, details FROM orders WHERE status = 'incomplete'")
        orders = cursor.fetchall()
        
        print(f"تم العثور على {len(orders)} طلب ناقص.")
        for order in orders:
            order_id, details = order
            print(f"معالجة الطلب رقم: {order_id}")
            cursor.execute("UPDATE orders SET status = 'completed' WHERE id = ?", (order_id,))
        
        conn.commit()
        conn.close()
        print("تم الانتهاء من متابعة الطلبات الناقصة بنجاح.")
    except Exception as e:
        print(f"حدث خطأ أثناء معالجة الطلبات: {e}", file=sys.stderr)
        sys.exit(1)

def main():
    print("بدء تشغيل النظام الرئيسي للطلبات الناقصة...")
    db_file = sys.argv[1] if len(sys.argv) > 1 else "orders.db"
    check_incomplete_orders(db_file)

if __name__ == "__main__":
    main()
```

```python
import unittest
import sqlite3
import os
from main import check_incomplete_orders

class TestIncompleteOrders(unittest.TestCase):
    def setUp(self):
        self.test_db = "test_orders.db"
        conn = sqlite3.connect(self.test_db)
        cursor = conn.cursor()
        cursor.execute("CREATE TABLE orders (id INTEGER PRIMARY KEY, status TEXT, details TEXT)")
        cursor.execute("INSERT INTO orders (status, details) VALUES ('incomplete', 'Test Order 1')")
        conn.commit()
        conn.close()

    def tearDown(self):
        if os.path.exists(self.test_db):
            os.remove(self.test_db)

    def test_check_incomplete_orders(self):
        check_incomplete_orders(self.test_db)
        conn = sqlite3.connect(self.test_db)
        cursor = conn.cursor()
        cursor.execute("SELECT status FROM orders WHERE id = 1")
        status = cursor.fetchone()[0]
        conn.close()
        self.assertEqual(status, 'completed')

if __name__ == '__main__':
    unittest.main()
```
