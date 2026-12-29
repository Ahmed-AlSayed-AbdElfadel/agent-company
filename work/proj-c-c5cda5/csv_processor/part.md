```python
import csv
import os

class Product:
    def __init__(self, name, price, link):
        self.name = name
        self.price = price
        self.link = link

    def __repr__(self):
        return f"Product(name='{self.name}', price='{self.price}', link='{self.link}')"

def process_csv(file_path):
    if not os.path.exists(file_path):
        raise FileNotFoundError("الملف غير موجود")
    
    if not file_path.lower().endswith('.csv'):
        raise ValueError("صيغة الملف غير مدعومة، يجب أن يكون CSV")

    products = []
    try:
        with open(file_path, mode='r', encoding='utf-8') as csvfile:
            reader = csv.reader(csvfile)
            header = next(reader, None)
            
            if not header or len(header) < 3:
                raise ValueError("الملف يجب أن يحتوي على 3 أعمدة على الأقل")

            for row in reader:
                if len(row) >= 3:
                    products.append(Product(row[0], row[1], row[2]))
        
        if not products:
            raise ValueError("الملف فارغ أو لا يحتوي على بيانات صالحة")
            
        return products

    except Exception as e:
        raise Exception(f"خطأ أثناء معالجة الملف: {str(e)}")
```

```python
def test_csv_processor():
    # إنشاء ملف تجريبي
    test_file = "test_data.csv"
    with open(test_file, 'w', encoding='utf-8') as f:
        f.write("name,price,link\n")
        f.write("منتج 1,100,http://link1.com\n")
        f.write("منتج 2,200,http://link2.com\n")
        f.write("منتج 3,300,http://link3.com\n")

    # اختبار القراءة الناجحة
    products = process_csv(test_file)
    assert len(products) == 3
    assert products[0].name == "منتج 1"
    assert products[1].price == "200"

    # اختبار ملف غير موجود
    try:
        process_csv("non_existent.csv")
    except FileNotFoundError:
        pass

    # اختبار صيغة خاطئة
    with open("test.txt", "w") as f:
        f.write("data")
    try:
        process_csv("test.txt")
    except ValueError:
        pass

    # تنظيف
    import os
    os.remove(test_file)
    os.remove("test.txt")
    print("تمت الاختبارات بنجاح")

if __name__ == "__main__":
    test_csv_processor()
```
