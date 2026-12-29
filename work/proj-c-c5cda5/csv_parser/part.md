```python
import csv
import io
from typing import List, Dict, Any


class ProductItem:
    def __init__(self, name: str, price: float, raw_data: Dict[str, Any]):
        self.name = name
        self.price = price
        self.raw_data = raw_data

    def __repr__(self) -> str:
        return f"ProductItem(name='{self.name}', price={self.price})"


class CSVParser:
    REQUIRED_COLUMNS = {"name", "price"}

    @staticmethod
    def parse_csv_string(csv_content: str) -> List[ProductItem]:
        if not csv_content or not csv_content.strip():
            raise ValueError("الملف فارغ أو لا يحتوي على بيانات.")

        f = io.StringIO(csv_content.strip())
        reader = csv.DictReader(f)

        if not reader.fieldnames:
            raise ValueError("ملف الـ CSV لا يحتوي على رؤوس أعمدة.")

        normalized_fields = {col.strip().lower() for col in reader.fieldnames}
        missing_columns = CSVParser.REQUIRED_COLUMNS - normalized_fields
        if missing_columns:
            raise ValueError(f"الأعمدة التالية مفقودة في ملف الـ CSV: {missing_columns}")

        products = []
        row_index = 1

        for row in reader:
            row_index += 1
            normalized_row = {k.strip().lower(): v.strip() for k, v in row.items() if k is not None}
            
            name = normalized_row.get("name", "")
            price_str = normalized_row.get("price", "")

            if not name:
                raise ValueError(f"خطأ في السطر رقم {row_index}: اسم المنتج فارغ.")

            try:
                price = float(price_str)
            except ValueError:
                raise ValueError(f"خطأ في السطر رقم {row_index}: السعر '{price_str}' غير صالح.")

            products.append(ProductItem(name=name, price=price, raw_data=row))

        if not products:
            raise ValueError("ملف الـ CSV لا يحتوي على أي منتجات.")

        return products
```

```python
import unittest

class TestCSVParser(unittest.TestCase):
    def test_parse_valid_csv(self):
        csv_data = "name,price\nمنتج أول,150.5\nمنتج تاني,200\nمنتج تالت,99.99"
        products = CSVParser.parse_csv_string(csv_data)
        
        self.assertEqual(len(products), 3)
        self.assertEqual(products[0].name, "منتج أول")
        self.assertEqual(products[0].price, 150.5)
        self.assertEqual(products[1].name, "منتج تاني")
        self.assertEqual(products[1].price, 200.0)
        self.assertEqual(products[2].name, "منتج تالت")
        self.assertEqual(products[2].price, 99.99)

    def test_parse_empty_file(self):
        with self.assertRaises(ValueError):
            CSVParser.parse_csv_string("")

    def test_parse_missing_columns(self):
        csv_data = "title,cost\nمنتج أول,150.5"
        with self.assertRaises(ValueError):
            CSVParser.parse_csv_string(csv_data)

    def test_parse_invalid_price(self):
        csv_data = "name,price\nمنتج أول,abc"
        with self.assertRaises(ValueError):
            CSVParser.parse_csv_string(csv_data)

if __name__ == "__main__":
    unittest.main()
```
