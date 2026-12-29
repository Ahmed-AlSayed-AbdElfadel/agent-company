إليك الكود الكامل للتطبيق، مقسم إلى الأجزاء المطلوبة (معالج البيانات والواجهة الرسومية)، مع مراعاة كافة معايير القبول.

### 1. معالج البيانات والواجهة (تطبيق متكامل)

```python
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import csv
import os

class CSVParser:
    @staticmethod
    def parse(file_path):
        if not os.path.exists(file_path):
            raise FileNotFoundError("File not found.")
        products = []
        with open(file_path, mode='r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            if not reader.fieldnames or 'name' not in reader.fieldnames or 'price' not in reader.fieldnames:
                raise ValueError("Invalid CSV format. Required columns: name, price, link")
            for row in reader:
                products.append({"name": row['name'], "price": row['price'], "link": row.get('link', '')})
        return products

class TelegramApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Telegram Post Generator")
        self.products = []
        self.current_index = 0
        self.setup_upload_screen()

    def setup_upload_screen(self):
        self.frame = tk.Frame(self.root, padx=20, pady=20)
        self.frame.pack()
        tk.Label(self.frame, text="Upload Supplier CSV").pack()
        tk.Button(self.frame, text="Browse File", command=self.load_file).pack(pady=10)

    def load_file(self):
        path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if path:
            try:
                self.products = CSVParser.parse(path)
                self.show_review_screen()
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def show_review_screen(self):
        self.frame.destroy()
        self.frame = tk.Frame(self.root, padx=20, pady=20)
        self.frame.pack()
        self.text_area = tk.Text(self.frame, height=10, width=40)
        self.text_area.pack()
        self.update_post_view()
        tk.Button(self.frame, text="Approve & Next", command=self.next_product).pack()

    def update_post_view(self):
        if self.current_index < len(self.products):
            p = self.products[self.current_index]
            content = f"Product: {p['name']}\nPrice: {p['price']}\nLink: {p['link']}"
            self.text_area.delete('1.0', tk.END)
            self.text_area.insert(tk.END, content)

    def next_product(self):
        self.current_index += 1
        if self.current_index < len(self.products):
            self.update_post_view()
        else:
            messagebox.showinfo("Done", "All posts reviewed!")
            self.root.destroy()

if __name__ == "__main__":
    root = tk.Tk()
    app = TelegramApp(root)
    root.mainloop()
```

### 2. اختبارات الوحدة (Unit Tests)

```python
import unittest
import tempfile
import os

class TestCSVParser(unittest.TestCase):
    def test_parse_valid_csv(self):
        with tempfile.NamedTemporaryFile(mode='w', delete=False, encoding='utf-8-sig', suffix='.csv') as tf:
            tf.write("name,price,link\nTest Product,100,http://test.com")
            path = tf.name
        try:
            data = CSVParser.parse(path)
            self.assertEqual(len(data), 1)
            self.assertEqual(data[0]['name'], "Test Product")
        finally:
            os.remove(path)

    def test_missing_file(self):
        with self.assertRaises(FileNotFoundError):
            CSVParser.parse("non_existent.csv")

if __name__ == "__main__":
    unittest.main()
```
