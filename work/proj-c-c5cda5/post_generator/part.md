إليك كود وحدة توليد نصوص التليجرام (post_generator.py) التي تقوم بتحويل بيانات المنتج إلى نص جاهز للنشر، مع مراعاة كافة المعايير المطلوبة.

```python
import json

def generate_telegram_post(product_data):
    """
    تأخذ بيانات المنتج وتطبقها على قالب ثابت لإنتاج نص بوست تليجرام.
    product_data: قاموس يحتوي على 'name', 'price', 'link'
    """
    name = product_data.get('name', 'منتج غير معروف')
    price = product_data.get('price', '0')
    link = product_data.get('link', '#')
    
    post_text = (
        f"📢 عرض جديد ومميز!\n\n"
        f"اسم المنتج: {name}\n"
        f"السعر: {price} ج.م\n\n"
        f"للطلب والشراء من هنا:\n{link}\n\n"
        f"سارع بالطلب قبل نفاذ الكمية!"
    )
    
    # معيار طول النص (يجب أن يكون أقل من 4096 حرفاً)
    if len(post_text) > 4096:
        raise ValueError("نص البوست يتجاوز الحد المسموح به في تليجرام (4096 حرف).")
        
    return post_text
```

اختبارات الوحدة (test_post_generator.py):

```python
def test_generator():
    test_data = {
        'name': 'سماعة بلوتوث',
        'price': '500',
        'link': 'https://example.com/item/1'
    }
    
    post = generate_telegram_post(test_data)
    
    # التأكد من وجود البيانات الأساسية
    assert 'سماعة بلوتوث' in post
    assert '500' in post
    assert 'https://example.com/item/1' in post
    
    # التأكد من طول النص
    assert len(post) < 4096
    
    # اختبار حالة البيانات الناقصة
    empty_data = {}
    post_empty = generate_telegram_post(empty_data)
    assert 'منتج غير معروف' in post_empty
    
    print("تمت الاختبارات بنجاح!")

if __name__ == "__main__":
    test_generator()
```
