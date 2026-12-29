```python
def format_telegram_post(product_name: str, price: str, buy_link: str) -> str:
    """توليد وتنسيق بوست تليجرام ثابت بناءً على بيانات المنتج."""
    return f"📦 اسم المنتج: {product_name}\n💰 السعر: {price} ج.م\n🔗 رابط الشراء: {buy_link}"


if __name__ == "__main__":
    # اختبارات الوحدة البسيطة للتأكد من صحة النصوص المخرجة
    name = "شاشة سمارت"
    price_val = "1500"
    link = "https://t.example.com/item"
    
    expected_output = (
        "📦 اسم المنتج: شاشة سمارت\n"
        "💰 السعر: 1500 ج.م\n"
        "🔗 رابط الشراء: https://t.example.com/item"
    )
    
    result = format_telegram_post(name, price_val, link)
    assert result == expected_output, f"فشل الاختبار! الناتج كان:\n{result}"
    print("تم اجتياز اختبار وحدة تنسيق بوستات تليجرام بنجاح!")
```
