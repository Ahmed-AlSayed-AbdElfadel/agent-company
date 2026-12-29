```python
def generate_telegram_post(product_data):
    """
    تقوم هذه الدالة بتحويل بيانات المنتج إلى نص بوست تليجرام منسق.
    المعايير: اسم المنتج، السعر، ورابط الشراء.
    """
    name = product_data.get("name", "منتج غير محدد")
    price = product_data.get("price", "0")
    link = product_data.get("link", "#")
    
    post_template = (
        f"🔥 **{name}** 🔥\n\n"
        f"💰 السعر: `{price}` ج.م\n"
        f"🛒 للطلب والشراء:\n{link}\n\n"
        f"✨ متوفر لفترة محدودة!"
    )
    return post_template

if __name__ == "__main__":
    # تجربة الوظيفة للتأكد من التنسيق
    sample_product = {
        "name": "سماعة بلوتوث",
        "price": "250",
        "link": "https://example.com/item/1"
    }
    print(generate_telegram_post(sample_product))
```

```python
def test_telegram_post_generator():
    """
    اختبار وحدة لتوليد البوستات للتأكد من سلامة المخرجات.
    """
    product = {"name": "Test", "price": "100", "link": "http://test.com"}
    result = generate_telegram_post(product)
    
    # التأكد من وجود العناصر الأساسية
    assert "Test" in result
    assert "100" in result
    assert "http://test.com" in result
    assert "🔥" in result
    
    # التأكد من عدم وجود قيم فارغة في حال نقص البيانات
    empty_product = {}
    result_empty = generate_telegram_post(empty_product)
    assert "منتج غير محدد" in result_empty
    assert "0" in result_empty
    
    print("تمت الاختبارات بنجاح!")

if __name__ == "__main__":
    test_telegram_post_generator()
```
