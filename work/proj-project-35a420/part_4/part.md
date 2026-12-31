```python
import sys
import csv
import json
import sqlite3

def انشاء_قاعدة_البيانات():
    try:
        الاتصال = sqlite3.connect('data_pipeline.db')
        المؤشر = الاتصال.cursor()
        المؤشر.execute('''
            CREATE TABLE IF NOT EXISTS السجلات (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                البيان TEXT,
                التاريخ TEXT
            )
        ''')
        الاتصال.commit()
        الاتصال.close()
        print("تم إنشاء قاعدة البيانات والجدول بنجاح.")
    except Exception as خطأ:
        print(f"حدث خطأ أثناء إنشاء قاعدة البيانات: {خطأ}")

def استيراد_ملف_csv(مسار_الملف):
    try:
        الاتصال = sqlite3.connect('data_pipeline.db')
        المؤشر = الاتصال.cursor()
        with open(مسار_الملف, mode='r', encoding='utf-8') as ملف:
            قارئ = csv.reader(ملف)
            next(قارئ, None)
            for صف in قارئ:
                if len(صف) >= 2:
                    المؤشر.execute('INSERT INTO السجلات (البيان, التاريخ) VALUES (?, ?)', (صف[0], صف[1]))
        الاتصال.commit()
        الاتصال.close()
        print(f"تم استيراد ملف الـ CSV بنجاح من المسار: {مسار_الملف}")
    except Exception as خطأ:
        print(f"حدث خطأ أثناء استيراد الملف: {خطأ}")

def تصدير_إلى_json():
    try:
        الاتصال = sqlite3.connect('data_pipeline.db')
        المؤشر = الاتصال.cursor()
        المؤشر.execute('SELECT id, البيان, التاريخ FROM السجلات')
        البيانات = المؤشر.fetchall()
        الاتصال.close()
        
        قائمة_النتائج = []
        for صف in البيانات:
            قائمة_النتائج.append({
                "المعرف": صف[0],
                "البيان": صف[1],
                "التاريخ": صف[2]
            })
            
        with open('output_data.json', 'w', encoding='utf-8') as ملف_json:
            json.dump(قائمة_النتائج, ملف_json, ensure_ascii=False, indent=4)
        print("تم تصدير البيانات بنجاح إلى ملف output_data.json")
    except Exception as خطأ:
        print(f"حدث خطأ أثناء التصدير: {خطأ}")

def main():
    print("بدء تشغيل خط بيانات الشركة...")
    انشاء_قاعدة_البيانات()
    
    if len(sys.argv) > 1:
        مسار_csv = sys.argv[1]
        استيراد_ملف_csv(مسار_csv)
    else:
        print("لم يتم تحديد ملف CSV للاستيراد عبر سطر الأوامر، سيتم التخطي والانتقال للتصدير.")
        
    تصدير_إلى_json()
    print("تم الانتهاء من كافة العمليات بنجاح.")

if __name__ == '__main__':
    main()
```

```python
import unittest
import os
import sqlite3
import main

class اختبارات_نظام_البيانات(unittest.TestCase):
    
    def setUp(self):
        if os.path.exists('data_pipeline.db'):
            os.remove('data_pipeline.db')
        if os.path.exists('output_data.json'):
            os.remove('output_data.json')
            
    def test_انشاء_قاعدة_البيانات(self):
        main.انشاء_قاعدة_البيانات()
        self.assertTrue(os.path.exists('data_pipeline.db'))
        
        اتصال = sqlite3.connect('data_pipeline.db')
        مؤشر = اتصال.cursor()
        مؤشر.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='السجلات';")
        جدول = مؤشر.fetchone()
        اتصال.close()
        self.assertIsNotNone(جدول)

if __name__ == '__main__':
    unittest.main()
```
