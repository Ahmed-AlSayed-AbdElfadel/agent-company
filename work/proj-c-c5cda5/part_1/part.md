إليك ملف `main.py` المخصص للعمل عبر سطر الأوامر، والذي يقوم بقراءة ملف CSV وتحويل البيانات إلى صيغة بوست تليجرام، مع مراعاة معايير القبول المطلوبة.

### ملف التشغيل الرئيسي (main.py)

```python
import csv
import sys

def generate_post(row):
    """تحويل صف البيانات إلى قالب بوست تليجرام"""
    name = row.get('name', 'منتج غير معروف')
    price = row.get('price', '0')
    link = row.get('link', '#')
    return f"📢 {name}\n💰 السعر: {price} ج.م\n🔗 رابط الشراء: {link}\n#عروض #تسوق"

def process_csv(file_path):
    """قراءة الملف ومعالجة البيانات"""
    try:
        with open(file_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            posts = [generate_post(row) for row in reader]
            return posts
    except Exception as e:
        return [f"خطأ في معالجة الملف: {e}"]

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("الاستخدام: python main.py <path_to_csv>")
    else:
        file_path = sys.argv[1]
        results = process_csv(file_path)
        for i, post in enumerate(results, 1):
            print(f"--- بوست رقم {i} ---")
            print(post)
            print("-" * 20)
```

### ملف الاختبارات (test_main.py)

```python
import os
import csv
from main import generate_post, process_csv

def test_logic():
    # اختبار توليد النص
    row = {'name': 'ساعة', 'price': '500', 'link': 'http://test.com'}
    expected = "📢 ساعة\n💰 السعر: 500 ج.م\n🔗 رابط الشراء: http://test.com\n#عروض #تسوق"
    assert generate_post(row) == expected, "فشل اختبار توليد النص"

    # اختبار معالجة الملف
    test_file = "test_data.csv"
    with open(test_file, 'w', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['name', 'price', 'link'])
        writer.writerow(['قلم', '10', 'http://pen.com'])
    
    results = process_csv(test_file)
    assert len(results) == 1, "فشل اختبار قراءة الملف"
    assert "قلم" in results[0], "فشل اختبار محتوى البيانات"
    
    os.remove(test_file)
    print("جميع الاختبارات اجتازت بنجاح!")

if __name__ == "__main__":
    test_logic()
```
