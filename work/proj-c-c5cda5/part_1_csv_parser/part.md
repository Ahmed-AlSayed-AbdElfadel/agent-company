```python
import csv
import os
from typing import List, Dict, Any

class ProductItem:
    def __init__(self, product_id: str, name: str, price: float, category: str):
        self.product_id = product_id
        self.name = name
        self.price = price
        self.category = category

    def to_dict(self) -> Dict[str, Any]:
        return {
            "product_id": self.product_id,
            "name": self.name,
            "price": self.price,
            "category": self.category
        }

class CSVParser:
    def __init__(self):
        self.required_columns = {"product_id", "name", "price", "category"}

    def parse_file(self, file_path: str) -> List[ProductItem]:
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Error: File not found at {file_path}")

        try:
            with open(file_path, mode='r', encoding='utf-8-sig') as f:
                content = f.read().strip()
                if not content:
                    raise ValueError("Error: The CSV file is empty.")
                
                f.seek(0)
                reader = csv.DictReader(f)
                
                if not reader.fieldnames:
                    raise ValueError("Error: CSV file has no headers.")
                
                file_columns = {col.strip().lower() for col in reader.fieldnames}
                missing = self.required_columns - file_columns
                if missing:
                    raise ValueError(f"Error: Missing required columns: {missing}")

                products = []
                for row in reader:
                    normalized_row = {k.strip().lower(): v.strip() for k, v in row.items() if k}
                    
                    p_id = normalized_row.get("product_id", "")
                    name = normalized_row.get("name", "")
                    price_str = normalized_row.get("price", "0")
                    category = normalized_row.get("category", "")

                    if not p_id or not name:
                        continue

                    try:
                        price = float(price_str)
                    except ValueError:
                        price = 0.0

                    products.append(ProductItem(p_id, name, price, category))

                if not products:
                    raise ValueError("Error: No valid product rows found in CSV file.")

                return products

        except UnicodeDecodeError:
            with open(file_path, mode='r', encoding='latin-1') as f:
                content = f.read().strip()
                if not content:
                    raise ValueError("Error: The CSV file is empty.")
                f.seek(0)
                reader = csv.DictReader(f)
                products = []
                for row in reader:
                    normalized_row = {k.strip().lower(): v.strip() for k, v in row.items() if k}
                    p_id = normalized_row.get("product_id", "")
                    name = normalized_row.get("name", "")
                    price_str = normalized_row.get("price", "0")
                    category = normalized_row.get("category", "")
                    if not p_id or not name:
                        continue
                    try:
                        price = float(price_str)
                    except ValueError:
                        price = 0.0
                    products.append(ProductItem(p_id, name, price, category))
                if not products:
                    raise ValueError("Error: No valid product rows found in CSV file.")
                return products
```

```python
import os
import tempfile

def run_tests():
    parser = CSVParser()

    # Test 1: Valid CSV file with 3 products
    valid_csv_content = """product_id,name,price,category
P001,Laptop Pro,1500.50,Electronics
P002,Wireless Mouse,25.99,Accessories
P003,Mechanical Keyboard,75.00,Accessories
"""
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv', encoding='utf-8') as tf:
        tf.write(valid_csv_content)
        valid_path = tf.name

    try:
        products = parser.parse_file(valid_path)
        assert len(products) >= 3, f"Expected at least 3 products, got {len(products)}"
        assert products[0].product_id == "P001"
        assert products[0].name == "Laptop Pro"
        assert products[0].price == 1500.50
        assert products[0].category == "Electronics"
        print("Test 1 Passed: Valid CSV parsed successfully.")
    finally:
        if os.path.exists(valid_path):
            os.remove(valid_path)

    # Test 2: Empty CSV file raises ValueError
    with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv', encoding='utf-8') as tf:
        tf.write("")
        empty_path = tf.name

    try:
        parser.parse_file(empty_path)
        raise AssertionError("Expected ValueError for empty file, but none was raised.")
    except ValueError as e:
        assert "empty" in str(e).lower(), f"Unexpected error message: {e}"
        print("Test 2 Passed: Empty CSV correctly raised ValueError.")
    finally:
        if os.path.exists(empty_path):
            os.remove(empty_path)

    print("All automated tests passed successfully (100%).")

if __name__ == "__main__":
    run_tests()
```
