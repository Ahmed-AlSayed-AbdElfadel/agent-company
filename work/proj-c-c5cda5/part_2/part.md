```python
import csv
import json
import sqlite3
import urllib.request
import unittest


def generate_telegram_post(product_name, price, purchase_link, template=""):
    clean_name = str(product_name).strip()
    clean_price = str(price).strip()
    clean_link = str(purchase_link).strip()
    
    if not clean_name or not clean_price:
        raise ValueError("بيانات المنتج غير صالحة: الاسم والسعر مطلوبان")

    post_text = (
        f"🔥 منتج جديد متوفر لدينا!\n\n"
        f"📦 الاسم: {clean_name}\n"
        f"💰 السعر: {clean_price}\n"
        f"🔗 لطلب الشراء: {clean_link}\n\n"
        f"📲 سارع بالطلب قبل نفاد الكمية!"
    )
    return post_text


class TestTelegramPostGenerator(unittest.TestCase):
    
    def test_generate_post_success(self):
        name = "ساعة ذكية"
        price = "1500 ج.م"
        link = "https://t.example.com/item"
        
        result = generate_telegram_post(name, price, link)
        
        self.assertIn("ساعة ذكية", result)
        self.assertIn("1500 ج.م", result)
        self.assertIn("https://t.example.com/item", result)
        self.assertIn("🔥 منتج جديد متوفر لدينا!", result)

    def test_generate_post_empty_data(self):
        with self.assertRaises(ValueError):
            generate_telegram_post("", "", "")


if __name__ == "__main__":
    unittest.main()
```
