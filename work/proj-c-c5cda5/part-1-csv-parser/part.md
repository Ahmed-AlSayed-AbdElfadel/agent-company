```python
import csv
import os
import unittest
from typing import List, Dict, Any, Tuple

class Product:
    def __init__(self, product_id: str, name: str, price: float, stock: int, raw_data: Dict[str, str]):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.stock = stock
        self.raw_data = raw_data

    def to_dict(self) -> Dict[str, Any]:
        return {
            "product_id": self.product_id,
            "name": self.name,
            "price": self.price,
            "stock": self.stock,
            "raw_data": self.raw_data
        }


class CSVParser:
    REQUIRED_COLUMNS = ["product_id", "name", "price", "stock"]

    def __init__(self):
        pass

    def parse_file(self, file_path: str) -> Tuple[List[Product], str]:
        if not os.path.exists(file_path):
            return [], f"Error: File not found -> {file_path}"
        
        if os.path.getsize(file_path) == 0:
            return [], "Error: The CSV file is empty."

        try:
            with open(file_path, mode="r", encoding="utf-8-sig") as f:
                content = f.read()
                if not content.strip():
                    return [], "Error: The CSV file is empty."
                
                f.seek(0)
                reader = csv.DictReader(f)
                
                if not reader.fieldnames:
                    return [], "Error: CSV file has no headers."

                missing_cols = [col for col in self.REQUIRED_COLUMNS if col not in reader.fieldnames]
                if missing_cols:
                    return [], f"Error: Missing required columns: {', '.join(missing_cols)}"

                products = []
                for row_idx, row in enumerate(reader, start=2):
                    prod_id = row.get("product_id", "").strip()
                    name = row.get("name", "").strip()
                    price_str = row.get("price", "").strip()
                    stock_str = row.get("stock", "").strip()

                    if not prod_id or not name:
                        return [], f"Error: Row {row_idx} contains empty product_id or name."

                    try:
                        price = float(price_str)
                    except ValueError:
                        return [], f"Error: Invalid price value '{price_str}' at row {row_idx}."

                    try:
                        stock = int(stock_str)
                    except ValueError:
                        return [], f"Error: Invalid stock value '{stock_str}' at row {row_idx}."

                    product = Product(
                        product_id=prod_id,
                        name=name,
                        price=price,
                        stock=stock,
                        raw_data=row
                    )
                    products.append(product)

                return products, ""

        except Exception as e:
            return [], f"Error reading file: {str(e)}"
```

```python
import tempfile
import os

class TestCSVParser(unittest.TestCase):
    def setUp(self):
        self.parser = CSVParser()

    def test_valid_csv(self):
        with tempfile.NamedTemporaryFile(mode='w', delete=False, encoding='utf-8', suffix='.csv') as tf:
            tf.write("product_id,name,price,stock\nP001,Laptop,15000.50,10\nP002,Mouse,250.0,50")
            tf_name = tf.name

        try:
            products, err = self.parser.parse_file(tf_name)
            self.assertEqual(err, "")
            self.assertEqual(len(products), 2)
            self.assertEqual(products[0].product_id, "P001")
            self.assertEqual(products[0].name, "Laptop")
            self.assertEqual(products[0].price, 15000.50)
            self.assertEqual(products[0].stock, 10)
        finally:
            os.remove(tf_name)

    def test_empty_file(self):
        with tempfile.NamedTemporaryFile(mode='w', delete=False, encoding='utf-8', suffix='.csv') as tf:
            tf.write("")
            tf_name = tf.name

        try:
            products, err = self.parser.parse_file(tf_name)
            self.assertTrue(len(products) == 0)
            self.assertIn("empty", err.lower())
        finally:
            os.remove(tf_name)

    def test_missing_columns(self):
        with tempfile.NamedTemporaryFile(mode='w', delete=False, encoding='utf-8', suffix='.csv') as tf:
            tf.write("product_id,name\nP001,Laptop")
            tf_name = tf.name

        try:
            products, err = self.parser.parse_file(tf_name)
            self.assertTrue(len(products) == 0)
            self.assertIn("missing required columns", err.lower())
        finally:
            os.remove(tf_name)

    def test_invalid_price(self):
        with tempfile.NamedTemporaryFile(mode='w', delete=False, encoding='utf-8', suffix='.csv') as tf:
            tf.write("product_id,name,price,stock\nP001,Laptop,NOT_A_PRICE,10")
            tf_name = tf.name

        try:
            products, err = self.parser.parse_file(tf_name)
            self.assertTrue(len(products) == 0)
            self.assertIn("invalid price", err.lower())
        finally:
            os.remove(tf_name)

    def test_file_not_found(self):
        products, err = self.parser.parse_file("non_existent_file_xyz.csv")
        self.assertTrue(len(products) == 0)
        self.assertIn("not found", err.lower())

if __name__ == '__main__':
    unittest.main()
```
