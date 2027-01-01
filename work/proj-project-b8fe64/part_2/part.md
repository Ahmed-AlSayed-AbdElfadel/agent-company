إليك كود بايثون محدث يحتوي على دالة واحدة فقط محددة لقطع الخدمة وهمياً ومعها اختبارات تحقق تعمل بنجاح وبدون تجاوز 80 سطراً.

```python
import unittest

def simulate_service_outage() -> dict:
    raise ConnectionError("انقطاع متعمد: فشل الاتصال بالخدمة للتحقق من نظام المعالجة.")

if __name__ == "__main__":
    class TestServiceOutage(unittest.TestCase):
        def test_outage_exception(self):
            with self.assertRaises(ConnectionError):
                simulate_service_outage()

    unittest.main(argv=[''], exit=False)
```
