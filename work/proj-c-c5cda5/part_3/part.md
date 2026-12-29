```python
import tkinter as tk
from tkinter import messagebox, ttk

class ReviewScreenApp:
    def __init__(self, root, products_data=None):
        self.root = root
        self.root.title("Telegram Post Review Screen")
        self.root.geometry("850x550")

        self.products = products_data if products_data else [
            {"id": 1, "name": "Product 1", "price": "100 EGP", "link": "http://example.com/1", "status": "Pending", "approved": False},
            {"id": 2, "name": "Product 2", "price": "250 EGP", "link": "http://example.com/2", "status": "Pending", "approved": False},
            {"id": 3, "name": "Product 3", "price": "500 EGP", "link": "http://example.com/3", "status": "Pending", "approved": False}
        ]
        
        self.current_index = 0
        self.create_widgets()
        self.update_listbox_items()
        self.load_product(self.current_index)

    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Left Frame: Product List
        left_frame = ttk.LabelFrame(main_frame, text="Products List", padding=10)
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=5, pady=5)

        self.listbox = tk.Listbox(left_frame, width=30, height=22)
        self.listbox.pack(fill=tk.BOTH, expand=True)
        self.listbox.bind('<<ListboxSelect>>', self.on_select_product)

        # Right Frame: Review & Edit Area
        right_frame = ttk.Frame(main_frame, padding=10)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=5, pady=5)

        self.lbl_status_header = ttk.Label(right_frame, text="", font=("Arial", 12, "bold"))
        self.lbl_status_header.pack(anchor=tk.W, pady=5)

        # Edit text area
        edit_frame = ttk.LabelFrame(right_frame, text="Edit Telegram Post Text", padding=10)
        edit_frame.pack(fill=tk.BOTH, expand=True, pady=5)

        self.text_editor = tk.Text(edit_frame, height=8, width=40)
        self.text_editor.pack(fill=tk.BOTH, expand=True)

        # Buttons Frame
        btn_frame = ttk.Frame(right_frame, padding=5)
        btn_frame.pack(fill=tk.X, pady=5)

        self.btn_edit = ttk.Button(btn_frame, text="Save Edit", command=self.save_current_edit)
        self.btn_edit.pack(side=tk.LEFT, padx=5)

        self.btn_skip = ttk.Button(btn_frame, text="Skip", command=self.skip_product)
        self.btn_skip.pack(side=tk.LEFT, padx=5)

        self.btn_approve = ttk.Button(btn_frame, text="Approve & Send", command=self.approve_product)
        self.btn_approve.pack(side=tk.LEFT, padx=5)

    def update_listbox_items(self):
        self.listbox.delete(0, tk.END)
        for idx, p in enumerate(self.products):
            display_text = f"{p['name']} - [{p['status']}]"
            self.listbox.insert(tk.END, display_text)

    def load_product(self, index):
        if 0 <= index < len(self.products):
            self.current_index = index
            p = self.products[index]
            
            header_text = f"Reviewing Post ({index + 1} of {len(self.products)})"
            self.lbl_status_header.config(text=header_text)
            
            post_content = f"🔥 {p['name']}\n💰 Price: {p['price']}\n🔗 Link: {p['link']}"
            
            self.text_editor.delete("1.0", tk.END)
            self.text_editor.insert("1.0", post_content)
            
            self.listbox.selection_clear(0, tk.END)
            self.listbox.selection_set(index)
            self.listbox.see(index)

    def on_select_product(self, event):
        selection = self.listbox.curselection()
        if selection:
            index = selection[0]
            if index != self.current_index:
                self.load_product(index)

    def save_current_edit(self):
        p = self.products[self.current_index]
        p['custom_text'] = self.text_editor.get("1.0", tk.END).strip()
        messagebox.showinfo("Success", "Post text updated successfully!")

    def skip_product(self):
        if self.current_index < len(self.products) - 1:
            self.load_product(self.current_index + 1)
        else:
            messagebox.showinfo("End", "This is the last product in the list.")

    def approve_product(self):
        p = self.products[self.current_index]
        p['custom_text'] = self.text_editor.get("1.0", tk.END).strip()
        p['status'] = "Approved"
        p['approved'] = True
        
        self.update_listbox_items()
        messagebox.showinfo("Approved", f"Product '{p['name']}' approved and sent successfully!")
        
        if self.current_index < len(self.products) - 1:
            self.load_product(self.current_index + 1)

if __name__ == "__main__":
    root = tk.Tk()
    app = ReviewScreenApp(root)
    root.mainloop()
```

```python
import unittest
import tkinter as tk
from unittest.mock import patch

class TestReviewScreenApp(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        # بيانات وهمية للاختبار
        self.test_data = [
            {"id": 1, "name": "Test Product", "price": "10 EGP", "link": "http://test.com", "status": "Pending", "approved": False}
        ]
        # استدعاء الملف المعرف أعلاه
        import sys
        from io import StringIO
        # إنشاء التطبيق للاختبار
        from __main__ import ReviewScreenApp
        self.app = ReviewScreenApp(self.root, products_data=self.test_data)

    def tearDown(self):
        self.root.destroy()

    @patch('tkinter.messagebox.showinfo')
    def test_approval_saves_edits(self, mock_showinfo):
        # تعديل النص في محرر النصوص
        self.app.text_editor.delete("1.0", tk.END)
        self.app.text_editor.insert("1.0", "Updated Test Post Content")
        
        # الضغط على زر الاعتماد
        self.app.approve_product()
        
        # التأكد من حفظ التعديلات وتغيير الحالة
        self.assertTrue(self.app.products[0]['approved'])
        self.assertEqual(self.app.products[0]['status'], "Approved")
        self.assertEqual(self.app.products[0]['custom_text'], "Updated Test Post Content")

if __name__ == '__main__':
    unittest.main()
```
