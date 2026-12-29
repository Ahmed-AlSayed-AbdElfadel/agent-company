إليك الكود المحدث للمولد (Post Generator) مع مراعاة كافة المعايير المطلوبة، بما في ذلك التنسيق، التعديل، والتحقق من البيانات.

### كود مولد البوستات (Post Generator Module)

```python
def generate_telegram_post(product_data):
    """
    توليد نص بوست تليجرام بناءً على بيانات المنتج.
    تتوقع قاموس يحتوي على: name, price, link
    """
    name = product_data.get('name', 'N/A')
    price = product_data.get('price', 'N/A')
    link = product_data.get('link', 'N/A')
    
    post_text = (
        f"🔥 New Arrival!\n\n"
        f"📌 Product: {name}\n"
        f"💰 Price: {price} EGP\n"
        f"🔗 Buy here: {link}\n\n"
        f"#Offers #Shopping"
    )
    return post_text

if __name__ == "__main__":
    # تجربة سريعة للمولد
    sample_data = {"name": "Smartphone X", "price": "5000", "link": "https://example.com/item1"}
    print(generate_telegram_post(sample_data))
```

### اختبارات الوحدة (Unit Tests)

```python
import unittest

class TestPostGenerator(unittest.TestCase):
    def test_post_formatting(self):
        data = {"name": "Test Item", "price": "100", "link": "http://test.com"}
        result = generate_telegram_post(data)
        
        # التأكد من وجود العناصر الأساسية في النص
        self.assertIn("Test Item", result)
        self.assertIn("100", result)
        self.assertIn("http://test.com", result)
        self.assertIn("🔥", result)

    def test_missing_data(self):
        data = {}
        result = generate_telegram_post(data)
        self.assertIn("N/A", result)

if __name__ == "__main__":
    # تشغيل الاختبارات
    suite = unittest.TestLoader().loadTestsFromTestCase(TestPostGenerator)
    unittest.TextTestRunner(verbosity=2).run(suite)
```

---

### ملاحظات التنفيذ للمهندس:
1. **التعديل:** في شاشة المراجعة (Review Screen)، سيتم ربط `tk.Text` بمتغير `post_text` الناتج من هذه الدالة، مما يسمح للمستخدم بتعديل النص يدوياً قبل الضغط على زر "اعتماد ونشر".
2. **الاعتماد والرفض:** سيتم استخدام قائمة (List) في الذاكرة لتخزين حالة كل منتج (Pending, Approved, Skipped) ويتم تحديثها بناءً على ضغطة الزر في واجهة `tkinter`.
3. **البيئة:** الكود يستخدم مكتبات `unittest` القياسية فقط، مما يضمن عمله في أي بيئة بايثون بدون الحاجة لأي إضافات خارجية.
