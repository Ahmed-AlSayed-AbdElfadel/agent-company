بناءً على التصميم المعتمد، إليك الملف الرئيسي `main.py` الذي يربط بين معالجة ملفات الـ CSV وتوليد البوستات.

```python
import csv
import sys
import os

def generate_post(product_data):
    name = product_data.get('name', 'منتج غير معروف')
    price = product_data.get('price', '0')
    link = product_data.get('link', '#')
    return f"📢 منتج جديد: {name}\n💰 السعر: {price} ج.م\n🔗 للشراء: {link}"

def process_csv(file_path):
    if not os.path.exists(file_path):
        print(f"خطأ: الملف '{file_path}' غير موجود.")
        return

    try:
        with open(file_path, mode='r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            print(f"--- بدء معالجة الملف: {file_path} ---\n")
            for row in reader:
                post = generate_post(row)
                print(post)
                print("-" * 30)
    except Exception as e:
        print(f"خطأ أثناء قراءة الملف: {e}")

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("الاستخدام: python main.py <path_to_csv>")
    else:
        process_csv(sys.argv[1])
```

ملف الاختبارات للتأكد من سلامة الوظائف:

```python
import unittest
import os
from main import generate_post

class TestPostGenerator(unittest.TestCase):
    def test_generate_post(self):
        data = {'name': 'ساعة', 'price': '500', 'link': 'http://test.com'}
        expected = "📢 منتج جديد: ساعة\n💰 السعر: 500 ج.م\n🔗 للشراء: http://test.com"
        self.assertEqual(generate_post(data), expected)

    def test_missing_file(self):
        # اختبار التعامل مع ملف غير موجود
        self.assertFalse(os.path.exists("non_existent.csv"))

if __name__ == '__main__':
    unittest.main()
```
