```python
import csv
import io
import unittest

def parse_supplier_csv(file_path):
    """
    قراءة ملف أسعار الموردين بصيغة CSV وتحويله لقائمة بيانات مهيأة.
    تتعامل مع الترميز utf-8 والحروف العربية بدقة.
    تقوم باستخراج الأعمدة الأساسية: اسم المنتج، السعر، الرابط.
    """
    products = []
    try:
        with open(file_path, mode='r', encoding='utf-8-sig', newline='') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                # تنظيف البيانات واستخراج الأعمدة المطلوبة مع دعم الأسماء الشائعة بالعربي والانجليزي
                name = row.get('اسم المنتج') or row.get('product_name') or row.get('name') or ''
                price = row.get('السعر') or row.get('price') or ''
                link = row.get('الرابط') or row.get('link') or row.get('url') or ''
                
                if name.strip():
                    products.append({
                        'name': name.strip(),
                        'price': price.strip(),
                        'link': link.strip()
                    })
    except Exception as e:
        raise RuntimeError(f"حدث خطأ أثناء قراءة الملف: {str(e)}")
        
    return products

if __name__ == '__main__':
    pass
```

```python
import unittest
import tempfile
import os

class TestSupplierCSVParser(unittest.TestCase):
    def test_parse_supplier_csv_success(self):
        # إنشاء ملف CSV تجريبي باختبار الحروف العربية والترميز الصحيح
        csv_content = "اسم المنتج,السعر,الرابط\nمنتج تجريبي أول,150.50,https://example.com/1\nمنتج ثانٍ,200,https://example.com/2\n"
        
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8-sig', delete=False, suffix='.csv') as tmp:
            tmp.write(csv_content)
            tmp_path = tmp.name

        try:
            # تنفيذ الدالة المطلوب اختبارها
            result = parse_supplier_csv(tmp_path)
            
            # التحقق من أن عدد العناصر يساوي 2 على الأقل (معايير القبول)
            self.assertGreaterEqual(len(result), 2)
            
            # التحقق من دقة البيانات المستخرجة والحروف العربية
            self.assertEqual(result[0]['name'], 'منتج تجريبي أول')
            self.assertEqual(result[0]['price'], '150.50')
            self.assertEqual(result[0]['link'], 'https://example.com/1')
            
            self.assertEqual(result[1]['name'], 'منتج ثانٍ')
            self.assertEqual(result[1]['price'], '200')
            
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

    def test_parse_empty_or_malformed(self):
        # اختبار ملف فارغ أو لا يحتوي على أعمدة صحيحة
        csv_content = "header1,header2\nval1,val2\n"
        with tempfile.NamedTemporaryFile(mode='w', encoding='utf-8', delete=False, suffix='.csv') as tmp:
            tmp.write(csv_content)
            tmp_path = tmp.name

        try:
            result = parse_supplier_csv(tmp_path)
            self.assertEqual(len(result), 0)
        finally:
            if os.path.exists(tmp_path):
                os.remove(tmp_path)

if __name__ == '__main__':
    unittest.main()
```
