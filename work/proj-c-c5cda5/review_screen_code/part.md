```python
import tkinter as tk
from tkinter import ttk, messagebox

class ReviewScreenApp:
    def __init__(self, root, products_data):
        self.root = root
        self.root.title("Review Telegram Posts")
        self.root.geometry("850x520")
        
        self.products = products_data
        self.current_index = 0
        
        self.create_widgets()
        self.load_product(self.current_index)

    def create_widgets(self):
        self.left_frame = ttk.Frame(self.root, padding=10)
        self.left_frame.pack(side=tk.LEFT, fill=tk.Y)
        
        self.right_frame = ttk.Frame(self.root, padding=10)
        self.right_frame.pack(side=tk.RIGHT, expand=True, fill=tk.BOTH)
        
        ttk.Label(self.left_frame, text="Products List", font=("Arial", 12, "bold")).pack(anchor=tk.W)
        
        self.product_listbox = tk.Listbox(self.left_frame, width=30, height=22)
        self.product_listbox.pack(pady=5, fill=tk.Y, expand=True)
        self.product_listbox.bind('<<ListboxSelect>>', self.on_select_product)
        
        self.refresh_listbox()

        ttk.Label(self.right_frame, text="Post Preview & Edit:", font=("Arial", 12, "bold")).pack(anchor=tk.W)
        
        self.text_editor = tk.Text(self.right_frame, width=50, height=14)
        self.text_editor.pack(pady=5, fill=tk.BOTH, expand=True)
        
        self.btn_frame = ttk.Frame(self.right_frame)
        self.btn_frame.pack(pady=10, fill=tk.X)
        
        self.edit_btn = ttk.Button(self.btn_frame, text="Edit", command=self.edit_post)
        self.edit_btn.pack(side=tk.LEFT, padx=5)
        
        self.skip_btn = ttk.Button(self.btn_frame, text="Skip", command=self.skip_post)
        self.skip_btn.pack(side=tk.LEFT, padx=5)
        
        self.approve_btn = ttk.Button(self.btn_frame, text="Approve & Send", command=self.approve_post)
        self.approve_btn.pack(side=tk.LEFT, padx=5)

    def refresh_listbox(self):
        self.product_listbox.delete(0, tk.END)
        for i, p in enumerate(self.products):
            status = " [Approved]" if p.get('approved') else (" [Skipped]" if p.get('skipped') else " [Pending]")
            self.product_listbox.insert(tk.END, f"{p['name']}{status}")

    def load_product(self, index):
        if 0 <= index < len(self.products):
            self.current_index = index
            product = self.products[index]
            self.text_editor.delete("1.0", tk.END)
            post_content = f"Product: {product['name']}\nPrice: {product['price']} EGP\nDescription: {product.get('desc', 'No description')}"
            self.text_editor.insert("1.0", post_content)
            self.product_listbox.selection_clear(0, tk.END)
            self.product_listbox.selection_set(index)
            self.product_listbox.see(index)

    def on_select_product(self, event):
        selection = self.product_listbox.curselection()
        if selection:
            index = selection[0]
            self.load_product(index)

    def edit_post(self):
        current_text = self.text_editor.get("1.0", tk.END).strip()
        self.products[self.current_index]['edited_text'] = current_text
        messagebox.showinfo("Success", "Post updated successfully!")
        self.refresh_listbox()

    def skip_post(self):
        self.products[self.current_index]['skipped'] = True
        self.products[self.current_index]['approved'] = False
        messagebox.showinfo("Skipped", "Post skipped.")
        self.refresh_listbox()
        self.next_product()

    def approve_post(self):
        self.products[self.current_index]['approved'] = True
        self.products[self.current_index]['skipped'] = False
        messagebox.showinfo("Approved", "Post approved and sent to Telegram!")
        self.refresh_listbox()
        self.next_product()

    def next_product(self):
        if self.current_index < len(self.products) - 1:
            self.load_product(self.current_index + 1)

if __name__ == "__main__":
    root = tk.Tk()
    sample_data = [
        {"name": "Product A", "price": "150", "desc": "High quality item A"},
        {"name": "Product B", "price": "300", "desc": "Best seller item B"},
        {"name": "Product C", "price": "450", "desc": "New arrival item C"}
    ]
    app = ReviewScreenApp(root, sample_data)
    root.mainloop()
```

```python
import unittest
import tkinter as tk
from review_screen import ReviewScreenApp

class TestReviewScreenApp(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.sample_data = [
            {"name": "Test Item 1", "price": "100", "desc": "Desc 1"},
            {"name": "Test Item 2", "price": "200", "desc": "Desc 2"}
        ]
        self.app = ReviewScreenApp(self.root, self.sample_data)

    def tearDown(self):
        self.root.destroy()

    def test_initial_state(self):
        self.assertEqual(self.app.current_index, 0)
        self.assertEqual(self.app.product_listbox.size(), 2)

    def test_approve_action(self):
        self.app.approve_post()
        self.assertTrue(self.app.products[0]['approved'])
        self.assertEqual(self.app.current_index, 1)

    def test_skip_action(self):
        self.app.skip_post()
        self.assertTrue(self.app.products[0]['skipped'])
        self.assertFalse(self.app.products[0]['approved'])
        self.assertEqual(self.app.current_index, 1)

    def test_edit_action(self):
        self.app.text_editor.insert(tk.END, "\nEdited line")
        self.app.edit_post()
        self.assertIn("Edited line", self.app.products[0]['edited_text'])

if __name__ == '__main__':
    unittest.main()
```
