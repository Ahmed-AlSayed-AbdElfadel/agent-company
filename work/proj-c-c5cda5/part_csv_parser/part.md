```python
import csv
import io
from typing import List, Dict, Any


class CSVParser:
    REQUIRED_COLUMNS = ['product_name', 'price', 'purchase_link']

    def __init__(self, file_content: str):
        self.file_content = file_content

    def parse(self) -> List[Dict[str, Any]]:
        if not self.file_content.strip():
            raise ValueError("الملف فارغ تماماً ولا يحتوي على أي بيانات.")

        f = io.StringIO(self.file_content.strip())
        
        try:
            sample = f.read(2048)
            f.seek(0)
            
            # محاولة اكتشاف الفاصل الصحيح
            dialect = csv.Sniffer().sniff(sample)
            reader = csv.DictReader(f, dialect=dialect)
        except Exception:
            f.seek(0)
            reader = csv.DictReader(f)

        if not reader.fieldnames:
            raise ValueError("ملف الـ CSV تالف أو لا يحتوي على صف رؤوس الأعمدة.")

        # تنظيف أسماء الأعمدة من المسافات الزائدة
        cleaned_fieldnames = [name.strip() for name in reader.fieldnames if name]
        
        for col in self.REQUIRED_COLUMNS:
            if col not in cleaned_fieldnames:
                raise ValueError(f"الملف غير مطابق. العمود المطلوب مفقود: {col}")

        products = []
        for row_num, row in enumerate(reader, start=2):
            if not any(row.values()):
                continue

            cleaned_row = {k.strip(): (v.strip() if v else '') for k, v in row.items() if k}
            
            product_name = cleaned_row.get('product_name', '')
            price = cleaned_row.get('price', '')
            purchase_link = cleaned_row.get('purchase_link', '')

            if not product_name or not price:
                # [ملاحظة تحتاج تأكيد]: هل يتم تخطي الصف الناقص أم إيقاف المعالجة كلياً؟ حالياً يتم تخطيه.
                continue

            products.append({
                'product_name': product_name,
                'price': price,
                'purchase_link': purchase_link
            })

        if not products:
            raise ValueError("الملف لا يحتوي على منتجات صالحة للمعالجة.")

        return products
```

```python
import unittest

class TestCSVParser(unittest.TestCase):
    
    def test_valid_csv_parsing(self):
        csv_data = "product_name,price,purchase_link\nمنتج 1,100 ج.م,http://example.com/1\nمنتج 2,250 ج.م,http://example.com/2"
        parser = CSVParser(csv_data)
        result = parser.parse()
        
        self.assertEqual(len(result), 2)
        self.assertEqual(result[0]['product_name'], "منتج 1")
        self.assertEqual(result[1]['price'], "250 ج.م")

    def test_empty_file_error(self):
        csv_data = "   \n "
        parser = CSVParser(csv_data)
        with self.assertRaises(ValueError) as context:
            parser.parse()
        self.assertIn("فارغ", str(context.exception))

    def test_missing_columns_error(self):
        csv_data = "wrong_column_1,wrong_column_2\nval1,val2"
        parser = CSVParser(csv_data)
        with self.assertRaises(ValueError) as context:
            parser.parse()
        self.assertIn("العمود المطلوب مفقود", str(context.exception))

    def test_corrupted_or_malformed_csv(self):
        csv_data = "product_name\n فقط اسم عمود بدون باقي البيانات"
        parser = CSVParser(csv_data)
        with self.assertRaises(ValueError) as context:
            parser.parse()

if __name__ == '__main__':
    unittest.main()
```
