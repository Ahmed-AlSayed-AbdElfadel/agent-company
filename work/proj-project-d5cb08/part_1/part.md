تصدير البيانات الجاهزة للطباعة من خلال سطر الأوامر باستخدام مكتبات بايثون القياسية فقط.

```python
import csv
import json
import sqlite3
import sys

def export_printable_report(db_path, output_file):
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    cursor.execute("SELECT name, department, salary FROM employees")
    rows = cursor.fetchall()
    conn.close()

    with open(output_file, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['الاسم', 'القسم', 'الراتب'])
        for row in rows:
            writer.writerow(row)
    
    print(f"تم تصدير الملف بنجاح إلى: {output_file}")
    return output_file

if __name__ == "__main__":
    db = "company.db"
    conn = sqlite3.connect(db)
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE IF NOT EXISTS employees (name TEXT, department TEXT, salary TEXT)")
    cursor.execute("INSERT INTO employees VALUES ('أحمد محمد', 'تقنية المعلومات', '5000')")
    conn.commit()
    conn.close()
    
    output = "printable_report.csv"
    export_printable_report(db, output)
```

اختبارات التحقق:

```python
import os
import sqlite3

def test_export_printable_report():
    test_db = "test_company.db"
    test_output = "test_report.csv"
    
    conn = sqlite3.connect(test_db)
    cursor = conn.cursor()
    cursor.execute("CREATE TABLE employees (name TEXT, department TEXT, salary TEXT)")
    cursor.execute("INSERT INTO employees VALUES ('محمود', 'المبيعات', '4000')")
    conn.commit()
    conn.close()
    
    result_file = export_printable_report(test_db, test_output)
    
    assert os.path.exists(result_file), "الملف الناتج غير موجود"
    
    with open(result_file, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        assert len(lines) >= 2, "الملف فارغ أو لا يحتوي على بيانات"
        assert "محمود" in lines[1], "البيانات المدخلة غير مطابقة"

    os.remove(test_db)
    os.remove(test_output)
    print("تم اجتياز الاختبارات بنجاح!")

if __name__ == "__main__":
    test_export_printable_report()
```
