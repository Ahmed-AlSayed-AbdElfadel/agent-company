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
