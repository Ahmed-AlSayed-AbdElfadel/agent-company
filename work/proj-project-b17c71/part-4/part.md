إليك برنامج التشغيل الرئيسي `main.py` لتوليد أفكار الصور وأوصاف المنتجات عبر سطر الأوامر باستخدام مكتبات بايثون القياسية فقط.

```python
import sys
import json

def generate_product_content(product_data):
    name = product_data.get("name", "منتج بدون اسم")
    category = product_data.get("category", "عام")
    features = product_data.get("features", [])
    
    ideas = [
        f"صورة تسويقية بخلفية استوديو بيضاء لتوضيح تفاصيل {name}",
        f"صورة نمط حياة (Lifestyle) تظهر استخدام {name} في بيئته الطبيعية",
        f"صورة مقربة (Close-up) تبرز أهم ميزة: {features[0] if features else 'الجودة العالية'}"
    ]
    
    description = f"تسوق الآن {name} ضمن قسم {category}. يتميز المنتج بأنه مصمم خصيصاً ليناسب احتياجاتك اليومية. أبرز المزايا تشمل: {', '.join(features)}. احصل عليه اليوم واستمتع بأفضل تجربة!"
    
    return {
        "product_name": name,
        "image_ideas": ideas,
        "description": description
    }

def main():
    sample_data = {
        "name": "ساعة ذكية رياضية",
        "category": "إلكترونيات",
        "features": ["مقاومة للماء", "تتبع نبضات القلب", "بطارية تدوم 7 أيام"]
    }
    
    print("--- نظام توليد أفكار الصور والأوصاف ---")
    print(f"بيانات المنتج المدخلة: {json.dumps(sample_data, ensure_ascii=False)}")
    print("-" * 40)
    
    result = generate_product_content(sample_data)
    
    print(f"اسم المنتج: {result['product_name']}\n")
    print("قائمة أفكار الصور المقترحة:")
    for i, idea in enumerate(result['image_ideas'], 1):
        print(f"  {i}. {idea}")
        
    print("\nوصف المنتج جاهز للنشر:")
    print(f"  {result['description']}")
    print("-" * 40)

if __name__ == "__main__":
    main()
```

وللتحقق من عمل الكود واجتياز معايير القبول، إليك اختبارات التأكد:

```python
import unittest

class TestProductContentGenerator(unittest.TestCase):
    def test_generate_product_content(self):
        data = {
            "name": "سماعة بلوتوث",
            "category": "صوتيات",
            "features": ["عزل ضوضاء", "صوت نقي"]
        }
        res = generate_product_content(data)
        self.assertEqual(res["product_name"], "سماعة بلوتوث")
        self.assertTrue(len(res["image_ideas"]) > 0)
        self.assertIn("عزل ضوضاء", res["description"])

if __name__ == "__main__":
    unittest.main(argv=['first-arg-is-ignored'], exit=False)
```
