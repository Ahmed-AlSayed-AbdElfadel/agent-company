```python
import csv
import io
import unittest

def generate_telegram_post(product_name, price, purchase_link):
    """
    يقوم بتوليد نص بوست تليجرام منسق ومخصص لكل منتج بناءً على القالب الثابت.
    """
    post_text = (
        f"🔥 منتج جديد مميز!\n\n"
        f"📦 اسم المنتج: {product_name}\n"
        f"💰 السعر: {price}\n"
        f"🔗 رابط الشراء: {purchase_link}\n\n"
        f"اطلبه دلوقتي قبل نفاد الكمية! 🛒"
    )
    return post_text

def process_csv_data(csv_file_content):
    """
    يستقبل محتوى ملف الـ CSV ويقوم بتحويل كل صف إلى بوست تليجرام جاهز.
    """
    posts = []
    f = io.StringIO(csv_file_content.strip())
    reader = csv.DictReader(f)
    
    for row in reader:
        name = row.get("name", "").strip()
        price = row.get("price", "").strip()
        link = row.get("link", "").strip()
        
        if name and price:
            post = generate_telegram_post(name, price, link)
            posts.append({
                "name": name,
                "price": price,
                "link": link,
                "post": post
            })
            
    return posts

if __name__ == "__main__":
    sample_csv = "name,price,link\nسماعة بلوتوث,500 ج.م,https://example.com/item1\nساعة أكياس,1200 ج.م,https://example.com/item2"
    result = process_csv_data(sample_csv)
    print(f"تم توليد {len(result)} بوست بنجاح.")
```

```python
import unittest

class TestTelegramGenerator(unittest.TestCase):
    
    def test_generate_single_post(self):
        name = "شاشة ذكية"
        price = "4500 ج.م"
        link = "https://test.com/tv"
        
        post = generate_telegram_post(name, price, link)
        
        self.assertIn(name, post)
        self.assertIn(price, post)
        self.assertIn(link, post)
        self.assertIn("🔥 منتج جديد مميز!", post)

    def test_process_csv_data_all_items(self):
        csv_data = (
            "name,price,link\n"
            "منتج أ,100,link1\n"
            "منتج ب,200,link2\n"
            "منتج ج,300,link3"
        )
        
        posts = process_csv_data(csv_data)
        self.assertEqual(len(posts), 3)
        self.assertEqual(posts[0]["name"], "منتج أ")
        self.assertIn("100", posts[0]["post"])
        self.assertEqual(posts[2]["link"], "link3")

if __name__ == "__main__":
    unittest.main()
```
