إليك كود بايثون لتوليد التقرير اليومي وتصديره كملف نصي من سطر الأوامر، ومكتوب باستخدام المكتبات القياسية فقط وبما لا يتجاوز 80 سطرًا.

```python
import sys
import os
import json

def generate_daily_report(completed, rejected, pending, filename="daily_report.txt"):
    report_data = (
        f"--- التقرير اليومي ---\n"
        f"[تم إنجازه]:\n{completed}\n\n"
        f"[تم رفضه وليه]:\n{rejected}\n\n"
        f"[مستني قرار]:\n{pending}\n"
    )
    with open(filename, "w", encoding="utf-8") as f:
        f.write(report_data)
    return filename

if __name__ == "__main__":
    if len(sys.argv) >= 4:
        comp, rej, pend = sys.argv[1], sys.argv[2], sys.argv[3]
    else:
        comp = "تطوير قاعدة البيانات"
        rej = "طلب واجهة الإضافات لعدم المطابقة"
        pend = "موافقة مدير المشروع على السيرفر"
    
    output_file = generate_daily_report(comp, rej, pend)
    print(f"تم إنشاء التقرير بنجاح في الملف: {output_file}")
```

إليك بلوك الاختبارات للتأكد من سلامة المخرج وتوليد الملف بشكل صحيح:

```python
import os

def test_generate_daily_report():
    test_file = "test_report.txt"
    comp = "مهمة أولى"
    rej = "مهمة ثانية مرفوضة"
    pend = "مهمة معلقة"
    
    filename = generate_daily_report(comp, rej, pend, filename=test_file)
    
    assert os.path.exists(filename), "الملف لم يتم إنشاؤه"
    
    with open(filename, "r", encoding="utf-8") as f:
        content = f.read()
        
    assert comp in content, "النص المنجز غير موجود في التقرير"
    assert rej in content, "النص المرفوض غير موجود في التقرير"
    assert pend in content, "النص المعلق غير موجود في التقرير"
    
    os.remove(filename)
    print("اجتازت الاختبارات بنجاح!")

if __name__ == "__main__":
    test_generate_daily_report()
```
