```python
import csv
import sys
import os

def process_supplier_csv(file_path):
    if not os.path.exists(file_path):
        print(f"خطأ: الملف غير موجود في المسار المحدد: {file_path}")
        return 1
    
    try:
        with open(file_path, mode='r', encoding='utf-8-sig') as file:
            reader = csv.DictReader(file)
            products = list(reader)
            
            if not products:
                print("تنبيه: الملف فارغ أو لا يحتوي على بيانات.")
                return 0
                
            print(f"تم بنجاح قراءة الملف. عدد المنتجات: {len(products)}\n")
            print("--- معاينة بوستات تليجرام المولدة ---")
            
            for index, row in enumerate(products, start=1):
                name = row.get('name', 'منتج غير معروف')
                price = row.get('price', '0')
                link = row.get('link', 'غير متوفر')
                
                telegram_post = f"🔥 عرض خاص!\n\n📦 المنتج: {name}\n💰 السعر: {price} ج.م\n🔗 للطلب: {link}\n\n#عروض #تسوق"
                
                print(f"\n[بوست رقم {index}]")
                print(telegram_post)
                print("-" * 30)
                
        return 0
    except Exception as e:
        print(f"حدث خطأ أثناء معالجة الملف: {e}")
        return 1

def main():
    if len(sys.argv) < 2:
        print("الاستخدام: python main.py <path_to_csv_file>")
        sys.exit(1)
    
    file_path = sys.argv[1]
    exit_code = process_supplier_csv(file_path)
    sys.exit(exit_code)

if __name__ == "__main__":
    main()
```

```python
import os
import sys
import subprocess

def test_main_cli():
    test_file = "test_suppliers.csv"
    
    with open(test_file, "w", encoding="utf-8") as f:
        f.write("name,price,link\n")
        f.write("سماعة بلوتوث,450,http://example.com/1\n")
        f.write("ساعة ذكية,1200,http://example.com/2\n")
    
    try:
        result = subprocess.run([sys.executable, "main.py", test_file], capture_output=True, text=True)
        assert result.returncode == 0
        assert "سماعة بلوتوث" in result.stdout
    finally:
        if os.path.exists(test_file):
            os.remove(test_file)

if __name__ == "__main__":
    test_main_cli()
    print("تم اجتياز الاختبار بنجاح!")
```
