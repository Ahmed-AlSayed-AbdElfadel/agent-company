```python
import csv
import io

def format_telegram_post(product_name: str, price: str, purchase_link: str) -> str:
    """Formats a single product row into a Telegram post according to the approved design."""
    return f"اسم المنتج: {product_name}\nالسعر: {price}\nرابط الشراء: {purchase_link}"

def parse_csv_products(csv_content: str) -> list:
    """Parses CSV content and returns a list of formatted posts dictionaries for the review interface."""
    f = io.StringIO(csv_content.strip())
    reader = csv.DictReader(f)
    posts = []
    for row in reader:
        name = row.get("name", "").strip()
        price = row.get("price", "").strip()
        link = row.get("link", "").strip()
        if name and price and link:
            post_text = format_telegram_post(name, price, link)
            posts.append({
                "name": name,
                "price": price,
                "link": link,
                "post_text": post_text,
                "status": "معلق"
            })
    return posts
```

```python
def run_tests():
    # Test 1: Formatting a single product post with required fields (name, price, purchase_link)
    name = "منتج X"
    price = "100 ج.م"
    link = "https://t.example.com/item"
    
    expected_post = "اسم المنتج: منتج X\nالسعر: 100 ج.م\nرابط الشراء: https://t.example.com/item"
    actual_post = format_telegram_post(name, price, link)
    assert actual_post == expected_post, f"Test 1 Failed: Got\n{actual_post}"

    # Test 2: Parsing CSV content and ensuring readiness for review screen with at least 3 items
    csv_data = """name,price,link
منتج 1,150 ج.م,https://t.example.com/1
منتج 2,200 ج.م,https://t.example.com/2
منتج 3,300 ج.م,https://t.example.com/3"""

    posts = parse_csv_products(csv_data)
    assert len(posts) >= 3, f"Test 2 Failed: Expected at least 3 posts, got {len(posts)}"
    assert posts[0]["name"] == "منتج 1", "Test 2 Failed: Product 1 name mismatch"
    assert "السعر: 200 ج.م" in posts[1]["post_text"], "Test 2 Failed: Product 2 price missing in formatted text"
    assert posts[2]["link"] == "https://t.example.com/3", "Test 2 Failed: Product 3 link mismatch"
    assert posts[0]["status"] == "معلق", "Test 2 Failed: Default review status should be pending"

    print("All unit tests passed successfully!")

if __name__ == "__main__":
    run_tests()
```
