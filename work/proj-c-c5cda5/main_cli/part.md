بناءً على التصميم المعتمد، هذا هو ملف `main.py` الذي يعمل كمدخل رئيسي للتطبيق، مع مراعاة معايير القبول والالتزام بالمكتبات القياسية فقط.

```python
import csv
import sys
import os

def process_csv(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError(f"الملف غير موجود: {file_path}")
    
    products = []
    with open(file_path, mode='r', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for row in reader:
            # توليد نص البوست بناءً على بيانات المنتج
            post = f"اسم المنتج: {row.get('name', 'N/A')}\nالسعر: {row.get('price', 'N/A')} ج.م"
            products.append({"name": row.get('name'), "post": post})
    return products

def main():
    if len(sys.argv) < 2:
        print("الاستخدام: python main.py <path_to_csv>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    try:
        print(f"جاري معالجة الملف: {file_path}...")
        products = process_csv(file_path)
        
        print("\n--- قائمة المنتجات المعالجة ---")
        for i, p in enumerate(products, 1):
            print(f"{i}. {p['name']}")
            print(f"   المحتوى: {p['post'].replace(chr(10), ' | ')}")
        print("-------------------------------\nتمت المعالجة بنجاح.")
        
    except Exception as e:
        print(f"خطأ أثناء المعالجة: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
```

اختبارات الوحدة (Unit Tests) للتأكد من سلامة المعالجة:

```python
import unittest
import os
import csv
from main import process_csv

class TestDataPipeline(unittest.TestCase):
    def setUp(self):
        self.test_file = "test_data.csv"
        with open(self.test_file, 'w', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['name', 'price'])
            writer.writerow(['منتج تجريبي', '100'])

    def tearDown(self):
        if os.path.exists(self.test_file):
            os.remove(self.test_file)

    def test_process_csv_success(self):
        products = process_csv(self.test_file)
        self.assertEqual(len(products), 1)
        self.assertEqual(products[0]['name'], 'منتج تجريبي')
        self.assertIn('100', products[0]['post'])

    def test_file_not_found(self):
        with self.assertRaises(FileNotFoundError):
            process_csv("non_existent.csv")

if __name__ == '__main__':
    unittest.main()
```
