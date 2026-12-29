```python
import csv
import io

class CSVProcessor:
    def __init__(self, file_path):
        self.file_path = file_path

    def process(self):
        products = []
        try:
            with open(self.file_path, mode='r', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                fieldnames = [name.strip().lower() for name in (reader.fieldnames or [])]
                
                required = ['name', 'price']
                for req in required:
                    if not any(req in field for field in fieldnames):
                        raise ValueError(f"الملف يفتقد عمود أساسي مطلوب: {req}")

                for row in reader:
                    normalized_row = {k.strip().lower(): v.strip() for k, v in row.items() if k}
                    name = normalized_row.get('name') or normalized_row.get('المنتج')
                    price = normalized_row.get('price') or normalized_row.get('السعر')
                    link = normalized_row.get('link') or normalized_row.get('رابط') or ''

                    if not name or not price:
                        continue
                    
                    products.append({
                        'name': name,
                        'price': price,
                        'link': link
                    })
        except FileNotFoundError:
            raise FileNotFoundError("لم يتم العثور على ملف الـ CSV المحدد.")
        except Exception as e:
            if isinstance(e, ValueError):
                raise e
            raise RuntimeError(f"حدث خطأ أثناء قراءة الملف: {str(e)}")

        return products
```

```python
import unittest
import tempfile
import os

class TestCSVProcessor(unittest.TestCase):
    def test_read_valid_csv(self):
        csv_content = "name,price,link\nقلم رصاص,5,http://example.com/pen\nكتاب برمجة,150,http://example.com/book"
        with tempfile.NamedTemporaryFile(mode='w', delete=False, encoding='utf-8', suffix='.csv') as tf:
            tf.write(csv_content)
            temp_name = tf.name

        try:
            processor = CSVProcessor(temp_name)
            result = processor.process()
            self.assertEqual(len(result), 2)
            self.assertEqual(result[0]['name'], 'قلم رصاص')
            self.assertEqual(result[0]['price'], '5')
            self.assertEqual(result[1]['name'], 'كتاب برمجة')
        finally:
            if os.path.exists(temp_name):
                os.remove(temp_name)

    def test_missing_column(self):
        csv_content = "title,cost\nقلم,5"
        with tempfile.NamedTemporaryFile(mode='w', delete=False, encoding='utf-8', suffix='.csv') as tf:
            tf.write(csv_content)
            temp_name = tf.name

        try:
            processor = CSVProcessor(temp_name)
            with self.assertRaises(ValueError):
                processor.process()
        finally:
            if os.path.exists(temp_name):
                os.remove(temp_name)

if __name__ == '__main__':
    unittest.main()
```
