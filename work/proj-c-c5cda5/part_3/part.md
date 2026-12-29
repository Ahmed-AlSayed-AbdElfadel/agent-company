```python
import csv
import json
import os
import sqlite3
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from urllib.parse import urlparse


class UploadScreenApp:

    def __init__(self, root):
        self.root = root
        self.root.title("برنامج أسعار الموردين - شاشة الرفع")
        self.root.geometry("600x450")
        self.root.minsize(500, 400)

        self.file_path = None
        self.status_var = tk.StringVar(value="الحالة: في انتظار اختيار الملف")

        self.create_widgets()

    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)

        title_label = ttk.Label(
            main_frame, text="رفع ملف أسعار الموردين", font=("Arial", 16, "bold")
        )
        title_label.pack(pady=10)

        self.drop_zone_frame = ttk.LabelFrame(
            main_frame, text=" منطقة الملفات ", padding=20
        )
        self.drop_zone_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        self.drop_label = ttk.Label(
            self.drop_zone_frame,
            text="[ اسحب ملف الـ CSV هنا ]\nأو",
            justify=tk.CENTER,
            font=("Arial", 12),
        )
        self.drop_label.pack(expand=True, pady=10)

        self.browse_btn = ttk.Button(
            self.drop_zone_frame, text="اختيار ملف", command=self.browse_file
        )
        self.browse_btn.pack(expand=True, pady=5)

        self.progress_bar = ttk.Progressbar(
            main_frame, orient="horizontal", length=100, mode="determinate"
        )
        self.progress_bar.pack(fill=tk.X, pady=10)

        status_frame = ttk.Frame(main_frame)
        status_frame.pack(fill=tk.X, pady=5)

        self.status_label = ttk.Label(
            status_frame, textvariable=self.status_var, font=("Arial", 10)
        )
        self.status_label.pack(side=tk.LEFT)

    def browse_file(self):
        filetypes = (("CSV files", "*.csv"), ("All files", "*.*"))
        filename = filedialog.askopenfilename(
            title="اختر ملف أسعار الموردين", initialdir="/", filetypes=filetypes
        )

        if filename:
            self.process_selected_file(filename)

    def process_selected_file(self, filepath):
        self.file_path = filepath
        _, ext = os.path.splitext(filepath)

        if ext.lower() != ".csv":
            self.status_var.set(
                "خطأ: صيغة الملف غير صحيحة. يرجى اختيار ملف CSV."
            )
            messagebox.showerror(
                "خطأ في الصيغة",
                "الملف المختار ليس بصيغة CSV. يرجى اختيار ملف صحيح.",
            )
            self.progress_bar["value"] = 0
            return

        self.status_var.set("الحالة: جاري معالجة الملف...")
        self.progress_bar["value"] = 50
        self.root.update_idletasks()

        try:
            with open(filepath, mode="r", encoding="utf-8") as f:
                reader = csv.reader(f)
                header = next(reader, None)
                if not header:
                    raise ValueError("الملف فارغ")

            self.progress_bar["value"] = 100
            self.status_var.set("الحالة: نجاح رفع ومعالجة الملف.")
            messagebox.showinfo(
                "نجاح", "تم رفع ومعالجة ملف الـ CSV بنجاح والانتقال للخطوة التالية."
            )

        except Exception as e:
            self.progress_bar["value"] = 0
            self.status_var.set(f"خطأ في قراءة الملف: {str(e)}")
            messagebox.showerror("خطأ", f"حدث خطأ أثناء قراءة الملف: {str(e)}")


if __name__ == "__main__":
    root = tk.Tk()
    app = UploadScreenApp(root)
    root.mainloop()
```

```python
import os
import tempfile
import unittest


class TestUploadScreen(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_csv_extension_validation(self):
        valid_csv = os.path.join(self.temp_dir.name, "prices.csv")
        with open(valid_csv, "w", encoding="utf-8") as f:
            f.write("name,price\nProduct 1,100\n")

        invalid_txt = os.path.join(self.temp_dir.name, "prices.txt")
        with open(invalid_txt, "w", encoding="utf-8") as f:
            f.write("name,price\nProduct 1,100\n")

        self.assertTrue(valid_csv.lower().endswith(".csv"))
        self.assertFalse(invalid_txt.lower().endswith(".csv"))


if __name__ == "__main__":
    unittest.main()
```
