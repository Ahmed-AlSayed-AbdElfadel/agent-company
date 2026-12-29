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


import os
