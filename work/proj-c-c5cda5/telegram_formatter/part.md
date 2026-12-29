إليك وحدة `telegram_formatter` المطورة باستخدام مكتبات بايثون القياسية، مع ضمان الالتزام بمعايير القبول والتحقق من طول النص.

```python
class TelegramFormatter:
    DEFAULT_TEMPLATE = "📦 المنتج: {name}\n💰 السعر: {price} ج.م\n🔗 الرابط: {link}"
    MAX_LENGTH = 4096

    def __init__(self, template=None):
        self.template = template or self.DEFAULT_TEMPLATE

    def format_post(self, product_data):
        if not all(k in product_data for k in ("name", "price", "link")):
            raise ValueError("بيانات المنتج ناقصة: يجب توفير name, price, link")
        
        post_text = self.template.format(
            name=product_data["name"],
            price=product_data["price"],
            link=product_data["link"]
        )
        
        if len(post_text) > self.MAX_LENGTH:
            return post_text[:self.MAX_LENGTH - 3] + "..."
        
        return post_text
```

اختبارات الوحدة للتأكد من مطابقة المعايير:

```python
def test_telegram_formatter():
    formatter = TelegramFormatter()
    
    # اختبار 1: توليد نص صحيح
    data = {"name": "لابتوب", "price": "15000", "link": "http://example.com"}
    result = formatter.format_post(data)
    assert "📦 المنتج: لابتوب" in result
    assert "💰 السعر: 15000 ج.م" in result
    
    # اختبار 2: التأكد من عدم تجاوز الحد الأقصى (4096 حرف)
    long_name = "A" * 5000
    long_data = {"name": long_name, "price": "0", "link": "http://test.com"}
    result_long = formatter.format_post(long_data)
    assert len(result_long) <= 4096
    
    print("الاختبارات تمت بنجاح.")

if __name__ == "__main__":
    test_telegram_formatter()
```
