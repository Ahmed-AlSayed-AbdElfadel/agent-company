```python
import csv
import io
import unittest


class Product:
    def __init__(self, name: str, price: float, link: str):
        if not name or not str(name).strip():
            raise ValueError("Product name cannot be empty")
        try:
            self.price = float(price)
        except (ValueError, TypeError):
            raise ValueError(f"Invalid price value: {price}")
        
        self.name = str(name).strip()
        self.link = str(link).strip() if link else ""

    def generate_telegram_post(self) -> str:
        return f"🔥 New Product:\n\n📌 Name: {self.name}\n💰 Price: {self.price} EGP\n🔗 Link: {self.link}"


def parse_supplier_csv(file_content: str) -> list[Product]:
    if not file_content or not str(file_content).strip():
        raise ValueError("The CSV file is empty")

    f = io.StringIO(file_content.strip())
    reader = csv.DictReader(f)
    
    if not reader.fieldnames:
        raise ValueError("The CSV file has no headers")

    required_columns = {"name", "price", "link"}
    actual_columns = {col.strip().lower() for col in reader.fieldnames}

    if not required_columns.issubset(actual_columns):
        raise ValueError(f"Missing required columns. Expected: {required_columns}, Found: {actual_columns}")

    products = []
    row_number = 1
    
    for row in reader:
        row_number += 1
        name = None
        price = None
        link = None
        
        for k, v in row.items():
            if k and k.strip().lower() == "name":
                name = v
            elif k and k.strip().lower() == "price":
                price = v
            elif k and k.strip().lower() == "link":
                link = v

        if not name or not price:
            raise ValueError(f"Row {row_number} is missing required data (name or price)")

        product = Product(name, price, link)
        products.append(product)

    if not products:
        raise ValueError("The CSV file contains headers but no product rows")

    return products
```

```python
import unittest

class TestSupplierCSVProcessor(unittest.TestCase):
    
    def test_valid_csv_parsing(self):
        csv_data = "name,price,link\nShoe,250.5,http://example.com/shoe\nWatch,500,http://example.com/watch"
        products = parse_supplier_csv(csv_data)
        self.assertEqual(len(products), 2)
        self.assertEqual(products[0].name, "Shoe")
        self.assertEqual(products[0].price, 250.5)
        self.assertEqual(products[0].link, "http://example.com/shoe")
        self.assertIn("Shoe", products[0].generate_telegram_post())

    def test_empty_content(self):
        with self.assertRaises(ValueError):
            parse_supplier_csv("")

    def test_whitespace_content(self):
        with self.assertRaises(ValueError):
            parse_supplier_csv("   \n  ")

    def test_no_headers(self):
        with self.assertRaises(ValueError):
            parse_supplier_csv("\n\n")

    def test_missing_required_columns(self):
        csv_data = "name,link\nShoe,http://example.com"
        with self.assertRaises(ValueError):
            parse_supplier_csv(csv_data)

    def test_empty_product_rows(self):
        csv_data = "name,price,link"
        with self.assertRaises(ValueError):
            parse_supplier_csv(csv_data)

    def test_row_missing_name(self):
        csv_data = "name,price,link\n,250,http://example.com"
        with self.assertRaises(ValueError):
            parse_supplier_csv(csv_data)

    def test_row_missing_price(self):
        csv_data = "name,price,link\nShoe,,http://example.com"
        with self.assertRaises(ValueError):
            parse_supplier_csv(csv_data)

    def test_invalid_price_value(self):
        with self.assertRaises(ValueError):
            Product("Test", "not-a-number", "link")

    def test_empty_product_name(self):
        with self.assertRaises(ValueError):
            Product("", 100, "link")

    def test_product_without_link(self):
        prod = Product("Test", 150, None)
        self.assertEqual(prod.link, "")


if __name__ == "__main__":
    unittest.main()
```
