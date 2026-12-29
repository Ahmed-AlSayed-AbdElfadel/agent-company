```python
import unittest


class TelegramPostGenerator:
    """وحدة توليد وتنسيق بوستات تليجرام بناءً على التصميم المعتمد."""

    MAX_LENGTH = 4096  # الحد الأقصى لطول الرسالة في تليجرام

    def __init__(self, template=None):
        # القالب الثابت حسب التصميم المعتمد في الشاشة الثانية
        self.template = (
            template
            or "اسم المنتج: {name}\nالسعر: {price} ج.م\nرابط الشراء: {link}"
        )

    def generate_post(self, product_data: dict) -> str:
        """تحويل بيانات المنتج إلى بوست تليجرام منسق مع التحقق من الحدود."""
        name = product_data.get("name", "منتج بدون اسم")
        price = product_data.get("price", "0")
        link = product_data.get("link", "غير متوفر")

        post_text = self.template.format(name=name, price=price, link=link)

        if len(post_text) > self.MAX_LENGTH:
            raise ValueError("النص الناتج يتجاوز الحد الأقصى المسموح به في تليجرام")

        return post_text


class TestTelegramPostGenerator(unittest.TestCase):
    """اختبارات وحدوية لوحدة توليد وتنسيق البوستات."""

    def setUp(self):
        self.generator = TelegramPostGenerator()

    def test_generate_standard_post(self):
        product = {
            "name": "شاشة سمارت 32 بوصة",
            "price": "3500",
            "link": "https://example.com/item/1",
        }
        expected = (
            "اسم المنتج: شاشة سمارت 32 بوصة\n"
            "السعر: 3500 ج.م\n"
            "رابط الشراء: https://example.com/item/1"
        )
        result = self.generator.generate_post(product)
        self.assertEqual(result, expected)

    def test_generate_missing_fields(self):
        product = {}
        expected = (
            "اسم المنتج: منتج بدون اسم\n"
            "السعر: 0 ج.م\n"
            "رابط الشراء: غير متوفر"
        )
        result = self.generator.generate_post(product)
        self.assertEqual(result, expected)

    def test_telegram_length_limit(self):
        # التأكد من عدم تجاوز الحد الأقصى
        long_name = "أ" * 5000
        product = {
            "name": long_name,
            "price": "100",
            "link": "https://example.com",
        }
        with self.assertRaises(ValueError):
            self.generator.generate_post(product)


if __name__ == "__main__":
    unittest.main()
```
