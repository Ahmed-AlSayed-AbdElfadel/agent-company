```python
import unittest

def generate_telegram_post(product):
    """
    تحويل بيانات المنتج إلى نص منشور تليجرام منسق وثابت.
    معالجة الحقول الناقصة أو النصوص الطويلة بدون أخطاء.
    """
    if not isinstance(product, dict):
        raise ValueError("Product must be a dictionary")

    name = str(product.get("name", "منتج بدون اسم")).strip()
    price = str(product.get("price", "غير محدد")).strip()
    link = str(product.get("link", "غير متوفر")).strip()

    # تقصير النصوص الطويلة جداً لضمان عدم تجاوز الحد الأقصى للتليجرام
    if len(name) > 200:
        name = name[:197] + "..."

    post_text = (
        f"🔥 عرض جديد! 🔥\n\n"
        f"📦 اسم المنتج: {name}\n"
        f"💰 السعر: {price}\n"
        f"🔗 للطلب والشراء: {link}\n\n"
        f"الكمية محدودة، اطلبه دلوقتي!"
    )

    return post_text
```

```python
class TestTelegramGenerator(unittest.TestCase):
    
    def test_standard_product(self):
        product = {
            "name": "سماعة بلوتوث",
            "price": "250 ج.م",
            "link": "https://example.com/item1"
        }
        post = generate_telegram_post(product)
        self.assertIn("سماعة بلوتوث", post)
        self.assertIn("250 ج.م", post)
        self.assertIn("https://example.com/item1", post)

    def test_missing_fields(self):
        product = {
            "name": "شاحن موبايل"
        }
        post = generate_telegram_post(product)
        self.assertIn("شاحن موبايل", post)
        self.assertIn("غير محدد", post)
        self.assertIn("غير متوفر", post)

    def test_long_product_name(self):
        long_name = "أ" * 250
        product = {
            "name": long_name,
            "price": "100",
            "link": "link"
        }
        post = generate_telegram_post(product)
        self.assertIn("...", post)
        self.assertNotIn(long_name, post)

    def test_invalid_input_type(self):
        with self.assertRaises(ValueError):
            generate_telegram_post("not a dict")

if __name__ == "__main__":
    unittest.main()
```
