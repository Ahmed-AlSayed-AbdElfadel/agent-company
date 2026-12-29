إليك وحدة معالجة ملفات الـ CSV المستقلة، مصممة للعمل كملف واحد يحتوي على المنطق والاختبارات لضمان الجودة:

```python
import csv
import os

def process_supplier_csv(file_path):
    """
    تقوم بقراءة ملف CSV واستخراج بيانات (الاسم، السعر، الرابط).
    تتحقق من وجود الأعمدة المطلوبة وتتجاهل الصفوف الناقصة.
    """
    if not os.path.exists(file_path):
        return {"status": "error", "message": "الملف غير موجود"}
    
    products = []
    required_columns = {'name', 'price', 'link'}
    
    try:
        with open(file_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames or not required_columns.issubset(set(reader.fieldnames)):
                return {"status": "error", "message": "أعمدة غير صحيحة. يجب توفر: name, price, link"}
            
            for row in reader:
                # التحقق من أن الحقول الأساسية ليست فارغة
                if row.get('name') and row.get('price'):
                    products.append({
                        'name': row['name'].strip(),
                        'price': row['price'].strip(),
                        'link': row.get('link', '').strip()
                    })
                    
        if not products:
            return {"status": "error", "message": "الملف فارغ أو لا يحتوي على بيانات صالحة"}
            
        return {"status": "success", "data": products}
    
    except Exception as e:
        return {"status": "error", "message": f"خطأ في معالجة الملف: {str(e)}"}

if __name__ == "__main__":
    # إنشاء ملف تجريبي للاختبار
    test_file = "test_data.csv"
    with open(test_file, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(['name', 'price', 'link'])
        writer.writerow(['منتج 1', '100', 'http://link1.com'])
        writer.writerow(['', '200', 'http://link2.com']) # صف ناقص سيتم تجاهله
    
    # اختبار الوظيفة
    result = process_supplier_csv(test_file)
    print(f"نتيجة الاختبار: {result['status']}")
    
    # تنظيف
    if os.path.exists(test_file):
        os.remove(test_file)
```

### اختبارات الوحدة (Unit Tests)
يمكن تشغيل هذا الكود للتأكد من صحة المعالجة:

```python
def run_tests():
    # اختبار ملف غير موجود
    assert process_supplier_csv("non_existent.csv")["status"] == "error"
    
    # اختبار ملف فارغ (بفرض إنشاء ملف فارغ)
    with open("empty.csv", "w") as f: pass
    assert process_supplier_csv("empty.csv")["status"] == "error"
    os.remove("empty.csv")
    
    print("جميع الاختبارات تمت بنجاح.")

if __name__ == "__main__":
    run_tests()
```
