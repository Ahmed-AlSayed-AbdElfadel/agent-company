إليك الكود المصدري الكامل للتطبيق (واجهة tkinter) مع دمج منطق المعالجة، يليه كود الاختبارات المستقل.

### أولاً: كود التطبيق (app.py)
```python
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import csv

class SupplierApp:
    def __init__(self, root):
        self.root = root
        self.root.title("مدير منشورات الموردين")
        self.products = []
        self.current_idx = 0
        self.create_upload_screen()

    def create_upload_screen(self):
        self.frame = tk.Frame(self.root, padx=20, pady=20)
        self.frame.pack()
        tk.Label(self.frame, text="رفع ملف أسعار الموردين (CSV)").pack()
        tk.Button(self.frame, text="اختر ملف", command=self.load_file).pack(pady=10)

    def load_file(self):
        path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if not path: return
        try:
            with open(path, encoding='utf-8') as f:
                self.products = list(csv.DictReader(f))
            if not self.products: raise ValueError("الملف فارغ")
            self.show_review_screen()
        except Exception as e:
            messagebox.showerror("خطأ", str(e))

    def show_review_screen(self):
        self.frame.destroy()
        self.frame = tk.Frame(self.root, padx=20, pady=20)
        self.frame.pack()
        self.post_text = tk.Text(self.frame, height=10, width=40)
        self.post_text.pack()
        self.update_post()
        tk.Button(self.frame, text="اعتماد ونشر", command=self.next_post).pack()

    def update_post(self):
        p = self.products[self.current_idx]
        content = f"📦 {p.get('name', 'N/A')}\n💰 {p.get('price', '0')} ج.م"
        self.post_text.delete(1.0, tk.END)
        self.post_text.insert(tk.END, content)

    def next_post(self):
        self.current_idx += 1
        if self.current_idx < len(self.products): self.update_post()
        else: messagebox.showinfo("نجاح", "تمت مراجعة جميع المنتجات")

if __name__ == "__main__":
    root = tk.Tk()
    app = SupplierApp(root)
    root.mainloop()
```

### ثانياً: كود الاختبارات (test_app.py)
```python
import unittest
import csv
import os

def process_data(file_path):
    if not os.path.exists(file_path): return []
    with open(file_path, encoding='utf-8') as f:
        return [row for row in csv.DictReader(f) if row.get('name')]

class TestAppLogic(unittest.TestCase):
    def setUp(self):
        self.test_file = "test.csv"
        
    def test_valid_csv(self):
        with open(self.test_file, 'w', encoding='utf-8') as f:
            f.write("name,price\nTest,100")
        data = process_data(self.test_file)
        self.assertEqual(len(data), 1)
        self.assertEqual(data[0]['name'], 'Test')

    def test_empty_csv(self):
        with open(self.test_file, 'w') as f: f.write("name,price\n")
        data = process_data(self.test_file)
        self.assertEqual(len(data), 0)

    def tearDown(self):
        if os.path.exists(self.test_file): os.remove(self.test_file)

if __name__ == "__main__":
    unittest.main()
```
