إليك ملف `main.py` الذي يدير تدفق التطبيق، مع فصل كامل للمنطق عن الواجهة، متبوعاً بملف الاختبارات الوحدة لضمان سلامة العمليات.

### ملف `main.py`
```python
import csv
import os
import sys

class DataProcessor:
    @staticmethod
    def process_csv(file_path):
        if not os.path.exists(file_path):
            raise FileNotFoundError("الملف غير موجود")
        
        products = []
        with open(file_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                if not row: continue
                products.append(row)
        
        if not products:
            raise ValueError("الملف فارغ")
        return products

def run_app(file_path):
    try:
        processor = DataProcessor()
        data = processor.process_csv(file_path)
        print(f"تمت معالجة {len(data)} منتج بنجاح.")
        return True
    except Exception as e:
        print(f"خطأ: {e}")
        return False

if __name__ == "__main__":
    if len(sys.argv) < 2:
        print("الاستخدام: python main.py <path_to_csv>")
    else:
        run_app(sys.argv[1])
```

### ملف `tests.py`
```python
import unittest
import os
import csv
from main import DataProcessor

class TestTelegramBotApp(unittest.TestCase):
    def setUp(self):
        self.test_file = "test_data.csv"
        with open(self.test_file, 'w', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['name', 'price'])
            writer.writerow(['Product 1', '100'])

    def tearDown(self):
        if os.path.exists(self.test_file):
            os.remove(self.test_file)

    def test_process_csv_success(self):
        processor = DataProcessor()
        data = processor.process_csv(self.test_file)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['name'], 'Product 1')

    def test_file_not_found(self):
        with self.assertRaises(FileNotFoundError):
            DataProcessor.process_csv("non_existent.csv")

    def test_empty_file(self):
        empty_file = "empty.csv"
        with open(empty_file, 'w') as f:
            pass
        with self.assertRaises(ValueError):
            DataProcessor.process_csv(empty_file)
        os.remove(empty_file)

if __name__ == "__main__":
    unittest.main()
```
