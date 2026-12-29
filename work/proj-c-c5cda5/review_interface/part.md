إليك الكود المحدث لواجهة مراجعة المنشورات، مع معالجة دقيقة لحدث اختيار العناصر وتجنب الأخطاء السابقة في التعامل مع الفهارس:

```python
import tkinter as tk
from tkinter import messagebox

class ReviewInterface:
    def __init__(self, root, data):
        self.root = root
        self.root.title("مراجعة البوستات")
        self.data = data
        self.current_index = 0

        self.sidebar = tk.Listbox(self.root, width=30, exportselection=False)
        self.sidebar.grid(row=0, column=0, rowspan=3, padx=10, pady=10, sticky="ns")
        self.sidebar.bind('<<ListboxSelect>>', self.on_select)

        for item in self.data:
            self.sidebar.insert(tk.END, item.get('name', 'بدون اسم'))

        self.text_area = tk.Text(self.root, height=10, width=50)
        self.text_area.grid(row=0, column=1, padx=10, pady=10)

        self.btn_edit = tk.Button(self.root, text="حفظ التعديل", command=self.save_edit)
        self.btn_edit.grid(row=1, column=1, sticky="w", padx=10)

        self.btn_approve = tk.Button(self.root, text="اعتماد ونشر", command=self.approve_post)
        self.btn_approve.grid(row=1, column=1, sticky="e", padx=10)

        if self.data:
            self.sidebar.select_set(0)
            self.load_content(0)

    def load_content(self, index):
        self.text_area.delete(1.0, tk.END)
        self.text_area.insert(tk.END, self.data[index].get('content', ''))

    def on_select(self, event):
        selection = self.sidebar.curselection()
        if selection:
            self.current_index = selection[0]
            self.load_content(self.current_index)

    def save_edit(self):
        new_content = self.text_area.get(1.0, tk.END).strip()
        self.data[self.current_index]['content'] = new_content
        messagebox.showinfo("تعديل", "تم حفظ التعديلات")

    def approve_post(self):
        product_name = self.data[self.current_index].get('name')
        print(f"تم اعتماد ونشر المنتج: {product_name}")
        messagebox.showinfo("اعتماد", f"تم اعتماد ونشر: {product_name}")

if __name__ == "__main__":
    sample_data = [
        {"name": "منتج 1", "content": "محتوى المنتج 1"},
        {"name": "منتج 2", "content": "محتوى المنتج 2"}
    ]
    root = tk.Tk()
    app = ReviewInterface(root, sample_data)
    root.mainloop()
```

```python
import unittest
import tkinter as tk

class TestReviewInterface(unittest.TestCase):
    def test_initialization(self):
        root = tk.Tk()
        data = [{"name": "Test", "content": "Content"}]
        app = ReviewInterface(root, data)
        self.assertEqual(app.data[0]['name'], "Test")
        root.destroy()

    def test_save_edit(self):
        root = tk.Tk()
        data = [{"name": "Test", "content": "Old"}]
        app = ReviewInterface(root, data)
        app.text_area.delete(1.0, tk.END)
        app.text_area.insert(tk.END, "New")
        app.save_edit()
        self.assertEqual(app.data[0]['content'], "New")
        root.destroy()

if __name__ == "__main__":
    unittest.main(argv=[''], exit=False)
```
