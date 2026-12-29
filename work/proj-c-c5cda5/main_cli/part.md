```python
import csv
import sys
import os

def process_csv_to_posts(file_path):
    """قراءة ملف الـ CSV وتوليد بوستات تليجرام لكل منتج"""
    if not os.path.exists(file_path):
        print(f"خطأ: الملف '{file_path}' غير موجود.")
        return []

    posts = []
    try:
        with open(file_path, mode='r', encoding='utf-8-sig') as file:
            reader = csv.DictReader(file)
            for row_num, row in enumerate(reader, start=1):
                name = row.get('name') or row.get('اسم المنتج') or f"منتج {row_num}"
                price = row.get('price') or row.get('السعر') or "غير متاح"
                link = row.get('link') or row.get('الرابط') or "#"
                
                post_text = f"🔥 {name}\n💰 السعر: {price} ج.م\n🛒 للطلب: {link}"
                posts.append(post_text)
    except Exception as e:
        print(f"حدث خطأ أثناء قراءة الملف: {e}")
        
    return posts

def main():
    if len(sys.argv) < 2:
        print("خطأ: لم يتم تحديد ملف الـ CSV.")
        print("الطريقة الصحيحة: python main.py <مسار_ملف_csv>")
        sys.exit(1)

    csv_file_path = sys.argv[1]
    print(f"جاري معالجة الملف: {csv_file_path}...\n")
    
    generated_posts = process_csv_to_posts(csv_file_path)
    
    if not generated_posts:
        print("لم يتم العثور على أي منتجات أو حدث خطأ في الملف.")
        return

    print(f"تم توليد {len(generated_posts)} بوست بنجاح:\n")
    print("=" * 40)
    
    for idx, post in enumerate(generated_posts, start=1):
        print(f"بوست رقم {idx}:")
        print(post)
        print("-" * 40)

if __name__ == "__main__":
    main()
```

```python
import unittest
import os
import tempfile
import sys

# ضمان إمكانية استيراد وحدة main بشكل صحيح في بيئة الاختبار
sys.path.insert(0, os.path.abspath(os.path.dirname(__file__)))
import main

class TestMainCLI(unittest.TestCase):
    def setUp(self):
        self.test_file = tempfile.NamedTemporaryFile(mode='w', delete=False, encoding='utf-8-sig', suffix='.csv')
        self.test_file.write("name,price,link\nمنتج تجريبي,150,http://example.com")
        self.test_file.close()

    def tearDown(self):
        if os.path.exists(self.test_file.name):
            os.unlink(self.test_file.name)

    def test_process_csv_to_posts_success(self):
        posts = main.process_csv_to_posts(self.test_file.name)
        self.assertEqual(len(posts), 1)
        self.assertIn("منتج تجريبي", posts[0])
        self.assertIn("150", posts[0])

    def test_process_csv_to_posts_not_found(self):
        posts = main.process_csv_to_posts("non_existent_file_12345.csv")
        self.assertEqual(posts, [])

if __name__ == '__main__':
    unittest.main()
```
