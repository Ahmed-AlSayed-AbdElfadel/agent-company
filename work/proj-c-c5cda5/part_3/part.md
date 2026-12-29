```python
import unittest

def generate_telegram_post(product_name, price, purchase_link):
    """
    يقوم بتحويل بيانات المنتج إلى قالب نصي جاهز للنشر على تليجرام.
    """
    template = (
        f"🚨 عرض جديد مميز!\n\n"
        f"📦 المنتج: {product_name}\n"
        f"💰 السعر: {price} ج.م\n\n"
        f"🔗 لطلب المنتج: {purchase_link}\n\n"
        f"✨ اطلب الآن الكمية محدودة!"
    )
    return template

class TestTelegramPostGenerator(unittest.TestCase):
    def test_generate_telegram_post(self):
        name = "شاشة ذكية"
        price = "1500"
        link = "https://example.com/item"
        
        post = generate_telegram_post(name, price, link)
        
        self.assertIn(name, post)
        self.assertIn(price, post)
        self.assertIn(link, post)
        self.assertIn("🚨 عرض جديد مميز!", post)

if __name__ == "__main__":
    unittest.main()
```
