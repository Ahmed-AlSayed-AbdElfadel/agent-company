import unittest


class TelegramPostGenerator:
    """Generates and formats Telegram posts from product data based on approved specs."""

    def __init__(self, template: str = "اسم المنتج: {name}\nالسعر: {price} ج.م\nرابط الشراء: {link}"):
        self.template = template

    def generate_post(self, product_name: str, price: str, link: str) -> str:
        """Generates the formatted Telegram post text for a given product."""
        return self.template.format(name=product_name, price=price, link=link)

    def update_post(self, current_text: str, updates: dict) -> str:
        """Allows programmatic updating/editing of specific fields in the post text."""
        lines = current_text.split("\n")
        data = {}
        for line in lines:
            if ":" in line:
                key, val = line.split(":", 1)
                data[key.strip()] = val.strip()

        name = updates.get("name", data.get("اسم المنتج", ""))
        price_raw = updates.get("price", data.get("السعر", "0 ج.م"))
        price = price_raw.replace(" ج.م", "").strip()
        link = updates.get("link", data.get("رابط الشراء", ""))

        return self.generate_post(name, price, link)


class TestTelegramPostGenerator(unittest.TestCase):
    """Unit tests confirming correctness of generated post texts for various products."""

    def setUp(self):
        self.generator = TelegramPostGenerator()

    def test_generate_post_correct_format(self):
        name = "منتج X"
        price = "100"
        link = "https://t.example.com/item"

        expected_output = "اسم المنتج: منتج X\nالسعر: 100 ج.م\nرابط الشراء: https://t.example.com/item"
        result = self.generator.generate_post(name, price, link)

        self.assertEqual(result, expected_output)

    def test_generate_post_different_product(self):
        name = "شاشة سمارت 32 بوصة"
        price = "4500"
        link = "https://t.example.com/tv32"

        expected_output = "اسم المنتج: شاشة سمارت 32 بوصة\nالسعر: 4500 ج.م\nرابط الشراء: https://t.example.com/tv32"
        result = self.generator.generate_post(name, price, link)

        self.assertEqual(result, expected_output)

    def test_update_post_text(self):
        initial_text = "اسم المنتج: منتج القديم\nالسعر: 200 ج.م\nرابط الشراء: https://t.example.com/old"
        updates = {"name": "منتج الجديد", "price": "300"}
        
        expected_output = "اسم المنتج: منتج الجديد\nالسعر: 300 ج.م\nرابط الشراء: https://t.example.com/old"
        result = self.generator.update_post(initial_text, updates)

        self.assertEqual(result, expected_output)


if __name__ == "__main__":
    unittest.main()
