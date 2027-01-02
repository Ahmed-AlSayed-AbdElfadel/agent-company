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


import os
import sqlite3
