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
