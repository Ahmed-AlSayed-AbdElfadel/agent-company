إليك وحدة معالجة ملفات الـ CSV، مصممة كملف واحد مستقل يتضمن المنطق والاختبارات لضمان التشغيل المباشر.

```python
import csv
import io
import os
from typing import List, Dict, Any

class ProductItem:
    """Data object for processed product data."""
    def __init__(self, product_id: str, name: str, price: str, stock: str, category: str = "General"):
        self.product_id = str(product_id).strip()
        self.name = str(name).strip()
        try:
            self.price = float(price)
        except (ValueError, TypeError):
            self.price = 0.0
        try:
            self.stock = int(stock)
        except (ValueError, TypeError):
            self.stock = 0
        self.category = str(category).strip() if category else "General"

    def to_dict(self) -> Dict[str, Any]:
        return {"product_id": self.product_id, "name": self.name, "price": self.price, "stock": self.stock, "category": self.category}

class CSVProcessor:
    """Processor to read and validate supplier CSV files."""
    REQUIRED_COLUMNS = {"product_id", "name", "price", "stock"}

    @staticmethod
    def process_file(file_path: str) -> List[ProductItem]:
        if not os.path.exists(file_path):
            raise FileNotFoundError("File not found.")
        if os.path.getsize(file_path) == 0:
            raise ValueError("File is empty.")

        products = []
        with open(file_path, mode='r', encoding='utf-8-sig', newline='') as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames or not CSVProcessor.REQUIRED_COLUMNS.issubset(set(reader.fieldnames)):
                raise ValueError(f"Missing required columns. Expected: {CSVProcessor.REQUIRED_COLUMNS}")
            
            for row in reader:
                products.append(ProductItem(
                    row['product_id'], row['name'], row['price'], row['stock'], row.get('category', 'General')
                ))
        return products

if __name__ == "__main__":
    # Unit Tests
    def run_tests():
        # Test 1: Valid CSV
        content = "product_id,name,price,stock\n1,Test Product,100.5,10"
        with open("test.csv", "w", encoding="utf-8") as f:
            f.write(content)
        
        results = CSVProcessor.process_file("test.csv")
        assert len(results) == 1
        assert results[0].name == "Test Product"
        assert results[0].price == 100.5
        
        # Test 2: Missing Columns
        with open("bad.csv", "w") as f:
            f.write("id,name\n1,test")
        try:
            CSVProcessor.process_file("bad.csv")
        except ValueError as e:
            assert "Missing required columns" in str(e)
            
        # Test 3: Empty File
        open("empty.csv", "w").close()
        try:
            CSVProcessor.process_file("empty.csv")
        except ValueError as e:
            assert "File is empty" in str(e)

        # Cleanup
        for f in ["test.csv", "bad.csv", "empty.csv"]:
            if os.path.exists(f): os.remove(f)
        print("All tests passed successfully.")

    run_tests()
```
