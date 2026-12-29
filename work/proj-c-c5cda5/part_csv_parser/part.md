```python
import csv
import io
from dataclasses import dataclass
from typing import List


@dataclass
class Product:
    sku: str
    name: str
    price: float
    stock: int


class CSVParserError(Exception):
    pass


class SupplierCSVParser:
    REQUIRED_COLUMNS = {"sku", "name", "price", "stock"}

    def parse_file(self, file_path: str) -> List[Product]:
        try:
            with open(file_path, mode="r", encoding="utf-8-sig") as f:
                content = f.read()
            return self.parse_string(content)
        except FileNotFoundError:
            raise CSVParserError("File not found.")
        except Exception as e:
            if isinstance(e, CSVParserError):
                raise e
            raise CSVParserError(f"Error reading file: {str(e)}")

    def parse_string(self, csv_content: str) -> List[Product]:
        if not csv_content.strip():
            raise CSVParserError("CSV file is empty.")

        f = io.StringIO(csv_content.strip())
        reader = csv.DictReader(f)

        if not reader.fieldnames:
            raise CSVParserError("CSV file has no headers.")

        file_columns = {col.strip().lower() for col in reader.fieldnames}
        missing_columns = self.REQUIRED_COLUMNS - file_columns
        if missing_columns:
            raise CSVParserError(f"Missing required columns: {missing_columns}")

        products = []
        row_count = 0

        for row in reader:
            row_count += 1
            cleaned_row = {k.strip().lower(): v.strip() for k, v in row.items() if k}

            sku = cleaned_row.get("sku", "")
            name = cleaned_row.get("name", "")
            price_str = cleaned_row.get("price", "")
            stock_str = cleaned_row.get("stock", "")

            if not sku or not name:
                raise CSVParserError(f"Row {row_count}: SKU and Name cannot be empty.")

            try:
                price = float(price_str)
            except ValueError:
                raise CSVParserError(f"Row {row_count}: Invalid price format '{price_str}'.")

            try:
                stock = int(stock_str)
            except ValueError:
                raise CSVParserError(f"Row {row_count}: Invalid stock format '{stock_str}'.")

            if price < 0 or stock < 0:
                raise CSVParserError(f"Row {row_count}: Price and stock must be non-negative.")

            products.append(Product(sku=sku, name=name, price=price, stock=stock))

        if len(products) < 3:
            raise CSVParserError(f"CSV file must contain at least 3 products, found {len(products)}.")

        return products
```

```python
import unittest

class TestSupplierCSVParser(unittest.TestCase):
    def setUp(self):
        self.parser = SupplierCSVParser()

    def test_valid_csv_parsing(self):
        csv_data = (
            "sku,name,price,stock\n"
            "SKU001,Product One,10.50,100\n"
            "SKU002,Product Two,20.00,50\n"
            "SKU003,Product Three,15.75,200\n"
        )
        products = self.parser.parse_string(csv_data)
        self.assertEqual(len(products), 3)
        self.assertEqual(products[0].sku, "SKU001")
        self.assertEqual(products[0].name, "Product One")
        self.assertEqual(products[0].price, 10.50)
        self.assertEqual(products[0].stock, 100)
        self.assertEqual(products[2].sku, "SKU003")

    def test_empty_csv(self):
        with self.assertRaises(CSVParserError) as context:
            self.parser.parse_string("")
        self.assertIn("empty", str(context.exception))

    def test_missing_columns(self):
        csv_data = (
            "sku,price,stock\n"
            "SKU001,10.50,100\n"
            "SKU002,20.00,50\n"
            "SKU003,15.75,200\n"
        )
        with self.assertRaises(CSVParserError) as context:
            self.parser.parse_string(csv_data)
        self.assertIn("Missing required columns", str(context.exception))

    def test_less_than_three_products(self):
        csv_data = (
            "sku,name,price,stock\n"
            "SKU001,Product One,10.50,100\n"
            "SKU002,Product Two,20.00,50\n"
        )
        with self.assertRaises(CSVParserError) as context:
            self.parser.parse_string(csv_data)
        self.assertIn("at least 3 products", str(context.exception))

    def test_invalid_data_types(self):
        csv_data = (
            "sku,name,price,stock\n"
            "SKU001,Product One,INVALID_PRICE,100\n"
            "SKU002,Product Two,20.00,50\n"
            "SKU003,Product Three,15.75,200\n"
        )
        with self.assertRaises(CSVParserError) as context:
            self.parser.parse_string(csv_data)
        self.assertIn("Invalid price format", str(context.exception))

    def test_negative_values(self):
        csv_data = (
            "sku,name,price,stock\n"
            "SKU001,Product One,-10.50,100\n"
            "SKU002,Product Two,20.00,50\n"
            "SKU003,Product Three,15.75,200\n"
        )
        with self.assertRaises(CSVParserError) as context:
            self.parser.parse_string(csv_data)
        self.assertIn("must be non-negative", str(context.exception))

if __name__ == "__main__":
    unittest.main()
```
