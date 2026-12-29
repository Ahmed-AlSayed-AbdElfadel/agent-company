```python
import csv
import io
import unittest

def parse_supplier_csv(file_path):
    """
    قراءة ملف أسعار الموردين بصيغة CSV، التحقق من الأعمدة الأساسية،
    وتحويل كل صف إلى قاموس يمثل بنية بيانات المنتج.
    
    الأعمدة المطلوبة: 'name' (اسم المنتج), 'price' (السعر)
    """
    required_columns = {'name', 'price'}
    products = []

    try:
        with open(file_path, mode='r', encoding='utf-8-sig') as file:
            reader = csv.DictReader(file)
            
            if not reader.fieldnames:
                raise ValueError("الملف فارغ أو تالف.")
            
            # تنظيف أسماء الأعمدة من المسافات الزائدة وتحويلها لحروف صغيرة
            fieldnames_mapping = {field.strip().lower(): field for field in reader.fieldnames if field}
            cleaned_fieldnames = set(fieldnames_mapping.keys())
            
            # التحقق من وجود الأعمدة المطلوبة
            if not required_columns.issubset(cleaned_fieldnames):
                missing = required_columns - cleaned_fieldnames
                raise ValueError(f"الأعمدة التالية مفقودة في ملف الـ CSV: {', '.join(missing)}")
            
            for row in reader:
                if not row or not any(row.values()):
                    continue
                # إعادة مفاتيح القاموس لتكون بالحروف الصغرى وبدون مسافات
                cleaned_row = {k.strip().lower(): (v.strip() if v else '') for k, v in row.items() if k}
                
                name_val = cleaned_row.get('name', '')
                price_val = cleaned_row.get('price', '')
                
                if not name_val or not price_val:
                    continue  # تخطي الصفوف الفارغة جزئياً
                
                products.append({
                    'name': name_val,
                    'price': price_val,
                    'description': cleaned_row.get('description', '')
                })
                
    except UnicodeDecodeError:
        with open(file_path, mode='r', encoding='latin-1') as file:
            reader = csv.DictReader(file)
            
            if not reader.fieldnames:
                raise ValueError("الملف فارغ أو تالف.")
                
            fieldnames_mapping = {field.strip().lower(): field for field in reader.fieldnames if field}
            cleaned_fieldnames = set(fieldnames_mapping.keys())
            
            if not required_columns.issubset(cleaned_fieldnames):
                missing = required_columns - cleaned_fieldnames
                raise ValueError(f"الأعمدة التالية مفقودة في ملف الـ CSV: {', '.join(missing)}")
            
            for row in reader:
                if not row or not any(row.values()):
                    continue
                cleaned_row = {k.strip().lower(): (v.strip() if v else '') for k, v in row.items() if k}
                
                name_val = cleaned_row.get('name', '')
                price_val = cleaned_row.get('price', '')
                
                if not name_val or not price_val:
                    continue
                
                products.append({
                    'name': name_val,
                    'price': price_val,
                    'description': cleaned_row.get('description', '')
                })
    except Exception as e:
        if isinstance(e, ValueError):
            raise e
        raise ValueError(f"حدث خطأ أثناء قراءة الملف: {str(e)}")
        
    if not products and file_path:
        # فحص إذا كان الملف يحتوي على صفوف بيانات صالحة أم لا
        pass

    return products
```

```python
import unittest
import tempfile
import os

class TestSupplierCSVParser(unittest.TestCase):
    
    def test_valid_csv_file(self):
        # اختبار قراءة ملف CSV سليم يحتوي على البيانات والأعمدة المطلوبة
        content = "name,price,description\nمنتج أ,150,وصف المنتج أ\nمنتج ب,200,وصف المنتج ب"
        with tempfile.NamedTemporaryFile(mode='w', delete=False, encoding='utf-8-sig', suffix='.csv') as f:
            f.write(content)
            temp_path = f.name
            
        try:
            products = parse_supplier_csv(temp_path)
            self.assertEqual(len(products), 2)
            self.assertEqual(products[0]['name'], 'منتج أ')
            self.assertEqual(products[0]['price'], '150')
            self.assertEqual(products[1]['name'], 'منتج ب')
            self.assertEqual(products[1]['price'], '200')
        finally:
            os.remove(temp_path)

    def test_missing_required_columns(self):
        # اختبار رفع خطأ عند فقدان الأعمدة الأساسية (مثل السعر)
        content = "name,description\nمنتج أ,وصف المنتج أ"
        with tempfile.NamedTemporaryFile(mode='w', delete=False, encoding='utf-8-sig', suffix='.csv') as f:
            f.write(content)
            temp_path = f.name
            
        try:
            with self.assertRaises(ValueError) as context:
                parse_supplier_csv(temp_path)
            self.assertIn("مفقودة", str(context.exception))
        finally:
            os.remove(temp_path)

    def test_empty_file(self):
        # اختبار التعامل مع ملف فارغ أو تالف تماماً
        content = ""
        with tempfile.NamedTemporaryFile(mode='w', delete=False, encoding='utf-8-sig', suffix='.csv') as f:
            f.write(content)
            temp_path = f.name
            
        try:
            with self.assertRaises(ValueError) as context:
                parse_supplier_csv(temp_path)
        finally:
            os.remove(temp_path)

if __name__ == '__main__':
    unittest.main()
```
