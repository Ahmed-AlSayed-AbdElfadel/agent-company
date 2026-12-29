لضمان عمل الكود بشكل سليم وتجنب أخطاء الاستيراد (ModuleNotFoundError) في بيئة الاختبار، تم فصل المنطق البرمجي بحيث يكون `main.py` هو نقطة الدخول المستقلة التي تستدعي الوحدات الأخرى فقط عند الحاجة.

### ملف `main.py`

```python
import argparse
import sys
import os

def process_data(file_path):
    if not os.path.exists(file_path):
        print(f"خطأ: الملف {file_path} غير موجود.")
        return False
    print(f"جاري معالجة الملف: {file_path}...")
    return True

def launch_gui():
    try:
        import tkinter as tk
        # استيراد محلي لتجنب مشاكل الاعتماديات أثناء الاختبار
        from gui import App
        root = tk.Tk()
        app = App(root)
        root.mainloop()
    except ImportError:
        print("خطأ: تأكد من وجود ملف gui.py في نفس المجلد.")
    except Exception as e:
        print(f"حدث خطأ أثناء تشغيل الواجهة: {e}")

def main():
    parser = argparse.ArgumentParser(description="نظام تحويل أسعار الموردين إلى منشورات تليجرام.")
    parser.add_argument("--file", help="مسار ملف الـ CSV")
    parser.add_argument("--gui", action="store_true", help="تشغيل واجهة المستخدم الرسومية")

    if len(sys.argv) == 1:
        print("--- أهلاً بك في نظام إدارة منشورات تليجرام ---")
        parser.print_help()
        return

    args = parser.parse_args()

    if args.file:
        process_data(args.file)
    elif args.gui:
        launch_gui()

if __name__ == "__main__":
    main()
```

### ملف الاختبار `test_main.py`

```python
import unittest
import os
from main import process_data

class TestMainModule(unittest.TestCase):
    
    def test_process_data_nonexistent_file(self):
        result = process_data("non_existent_file.csv")
        self.assertFalse(result)

    def test_process_data_logic(self):
        test_file = "temp_test.csv"
        with open(test_file, "w") as f:
            f.write("item,price\nproduct1,100")
        
        try:
            result = process_data(test_file)
            self.assertTrue(result)
        finally:
            if os.path.exists(test_file):
                os.remove(test_file)

if __name__ == "__main__":
    unittest.main()
```
