```python
import csv
import io
import unittest

class SupplierCSVProcessor:
    def __init__(self, file_path=None):
        self.file_path = file_path

    def process_file(self, file_content=None):
        products = []
        try:
            if file_content:
                f = io.StringIO(file_content)
            elif self.file_path:
                f = open(self.file_path, mode='r', encoding='utf-8-sig', errors='ignore')
            else:
                raise ValueError("No file path or content provided.")

            reader = csv.DictReader(f)
            
            if not reader.fieldnames:
                if file_content is not None:
                    f.close()
                return []

            for row in reader:
                name = row.get('name') or row.get('Name') or row.get('اسم المنتج')
                price = row.get('price') or row.get('Price') or row.get('السعر')
                description = row.get('description') or row.get('Description') or row.get('الوصف', '')

                if name and price:
                    products.append({
                        "name": name.strip(),
                        "price": price.strip(),
                        "description": description.strip()
                    })

            if not file_content and self.file_path:
                f.close()

        except Exception as e:
            print(f"Error processing CSV: {e}")
            return []

        return products

if __name__ == "__main__":
    sample_csv = "name,price,description\nProduct A,100,Desc A\nProduct B,200,Desc B"
    processor = SupplierCSVProcessor()
    result = processor.process_file(file_content=sample_csv)
    print("Parsed Products:", result)
```

```python
class TestSupplierCSVProcessor(unittest.TestCase):
    def test_process_valid_csv(self):
        csv_data = "name,price,description\niPhone 13,15000,Good phone\nSamsung S21,12000,Nice display"
        processor = SupplierCSVProcessor()
        products = processor.process_file(file_content=csv_data)
        
        self.assertEqual(len(products), 2)
        self.assertEqual(products[0]["name"], "iPhone 13")
        self.assertEqual(products[0]["price"], "15000")
        self.assertEqual(products[1]["name"], "Samsung S21")

    def test_process_empty_csv(self):
        csv_data = ""
        processor = SupplierCSVProcessor()
        products = processor.process_file(file_content=csv_data)
        
        self.assertEqual(len(products), 0)

if __name__ == "__main__":
    unittest.main()
```
