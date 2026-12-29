ده كود بايثون بينشئ صفحة HTML بتصميم نظيف ومنسق لهيكلة الواجهة الرئيسية، وفيه نموذج لإدخال أسعار الموردين وجدول لعرض النتائج بعمودين، ومن غير استخدام أي مكتبات خارجية.

```python
import html

def generate_main_interface_html():
    html_content = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <title>الواجهة الرئيسية - مقارنة أسعار الموردين</title>
    <style>
        body { font-family: Tahoma, sans-serif; background: #f4f4f9; margin: 0; padding: 20px; color: #333; }
        .container { max-width: 800px; margin: auto; background: #fff; padding: 20px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); }
        h2 { color: #2c3e50; border-bottom: 2px solid #eee; padding-bottom: 10px; }
        .form-group { margin-bottom: 15px; }
        label { display: block; margin-bottom: 5px; font-weight: bold; }
        input[type="text"], input[type="number"] { width: 100%; padding: 8px; box-sizing: border-box; border: 1px solid #ccc; border-radius: 4px; }
        button { background: #3498db; color: white; border: none; padding: 10px 15px; border-radius: 4px; cursor: pointer; }
        button:hover { background: #2980b9; }
        table { width: 100%; border-collapse: collapse; margin-top: 20px; }
        th, td { border: 1px solid #ddd; padding: 10px; text-align: right; }
        th { background: #f8f9fa; }
    </style>
</head>
<body>
    <div class="container">
        <h2>إدخال بيانات الموردين</h2>
        <form id="supplierForm">
            <div class="form-group">
                <label for="supplierName">اسم المورد:</label>
                <input type="text" id="supplierName" name="supplierName" required>
            </div>
            <div class="form-group">
                <label for="supplierPrice">السعر المقترح:</label>
                <input type="number" id="supplierPrice" name="supplierPrice" step="0.01" required>
            </div>
            <button type="submit">إضافة وحفظ</button>
        </form>
        <h2>نتائج المقارنة</h2>
        <table>
            <thead>
                <tr>
                    <th>المورد</th>
                    <th>السعر</th>
                </tr>
            </thead>
            <tbody id="resultsTableBody">
                <tr>
                    <td>مورد افتراضي أ</td>
                    <td>150.00</td>
                </tr>
            </tbody>
        </table>
    </div>
</body>
</html>"""
    return html_content

if __name__ == "__main__":
    output = generate_main_interface_html()
    lines_count = len(output.splitlines())
    print(f"عدد الأسطر الكلي: {lines_count}")
    assert "<form" in output, "العنصر form غير موجود"
    assert "<table" in output, "عنصر الجدول غير موجود"
    assert lines_count <= 80, "عدد الأسطر يتجاوز 80 سطرًا"
    print("تم اجتياز جميع الاختبارات بنجاح.")
```
