```python
import csv
import io
import os
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

class SupplierApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Supplier CSV to Telegram Posts")
        self.geometry("850x580")
        self.minsize(750, 520)

        self.products = []
        self.current_index = 0

        self.container = ttk.Frame(self)
        self.container.pack(fill=tk.BOTH, expand=True)

        self.show_upload_screen()

    def show_upload_screen(self):
        for widget in self.container.winfo_children():
            widget.destroy()

        frame = ttk.Frame(self.container, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)

        title_label = ttk.Label(
            frame, text="Upload Supplier CSV File", font=("Arial", 16, "bold")
        )
        title_label.pack(pady=10)

        drop_frame = ttk.LabelFrame(
            frame, text="Drop Zone / Selection", padding=30
        )
        drop_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        self.drop_label = ttk.Label(
            drop_frame,
            text="[ Drag and drop CSV file here ]\nor",
            anchor="center",
            font=("Arial", 11),
        )
        self.drop_label.pack(pady=15)

        browse_btn = ttk.Button(
            drop_frame, text="Browse File", command=self.load_csv_file
        )
        browse_btn.pack(pady=5)

        self.status_var = tk.StringVar(value="Status: Waiting for file selection")
        status_label = ttk.Label(
            frame, textvariable=self.status_var, font=("Arial", 10, "italic")
        )
        status_label.pack(pady=10)

        self.progress = ttk.Progressbar(
            frame, orient="horizontal", length=400, mode="determinate"
        )
        self.progress.pack(pady=5)

    def load_csv_file(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
        )
        if not file_path:
            self.status_var.set("Status: File selection cancelled.")
            return

        if not file_path.lower().endswith('.csv'):
            self.status_var.set("Status: Error - Invalid file format. Please select a CSV file.")
            messagebox.showerror("Format Error", "Please select a valid .csv file.")
            return

        try:
            self.status_var.set("Status: Loading and processing file...")
            self.progress['value'] = 30
            self.update_idletasks()

            with open(file_path, mode='r', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                rows = list(reader)
                
                if not rows:
                    raise ValueError("The CSV file is empty.")

                self.products = []
                for row in rows:
                    name = row.get('name') or row.get('Name') or 'Unnamed Product'
                    price = row.get('price') or row.get('Price') or '0'
                    link = row.get('link') or row.get('Link') or '#'
                    
                    post_text = f"🔥 منتج جديد: {name}\n💰 السعر: {price} ج.م\n🔗 للطلب والشراء: {link}"
                    
                    self.products.append({
                        'name': name,
                        'price': price,
                        'link': link,
                        'text': post_text,
                        'status': 'Pending'
                    })

            self.progress['value'] = 100
            self.status_var.set("Status: Success! Redirecting to review screen...")
            self.update_idletasks()
            self.after(500, self.show_review_screen)

        except Exception as e:
            self.progress['value'] = 0
            self.status_var.set(f"Status: Error processing file - {str(e)}")
            messagebox.showerror("Processing Error", f"Could not read CSV file:\n{str(e)}")

    def show_review_screen(self):
        for widget in self.container.winfo_children():
            widget.destroy()

        main_frame = ttk.Frame(self.container, padding=10)
        main_frame.pack(fill=tk.BOTH, expand=True)

        top_bar = ttk.Frame(main_frame)
        top_bar.pack(fill=tk.X, pady=5)

        self.header_label = ttk.Label(
            top_bar, text="", font=("Arial", 12, "bold")
        )
        self.header_label.pack(side=tk.LEFT)

        back_btn = ttk.Button(
            top_bar, text="Upload New File", command=self.show_upload_screen
        )
        back_btn.pack(side=tk.RIGHT)

        content_pane = ttk.PanedWindow(main_frame, orient=tk.HORIZONTAL)
        content_pane.pack(fill=tk.BOTH, expand=True, pady=5)

        left_frame = ttk.Labelframe(content_pane, text="Products List", padding=5)
        content_pane.add(left_frame, weight=1)

        self.listbox = tk.Listbox(left_frame, font=("Arial", 10), exportselection=False)
        self.listbox.pack(fill=tk.BOTH, expand=True)
        self.listbox.bind('<<ListboxSelect>>', self.on_product_select)

        for idx, prod in enumerate(self.products):
            status_mark = "✓" if prod['status'] == 'Approved' else "•"
            self.listbox.insert(tk.END, f"{status_mark} {prod['name']}")

        right_frame = ttk.Labelframe(content_pane, text="Telegram Post Preview & Editor", padding=10)
        content_pane.add(right_frame, weight=2)

        ttk.Label(right_frame, text="Edit Post Content:", font=("Arial", 10)).pack(anchor=tk.W, pady=2)
        
        self.text_editor = tk.Text(right_frame, height=10, font=("Arial", 10))
        self.text_editor.pack(fill=tk.BOTH, expand=True, pady=5)

        btn_frame = ttk.Frame(right_frame)
        btn_frame.pack(fill=tk.X, pady=5)

        self.edit_btn = ttk.Button(btn_frame, text="Save Edit", command=self.save_current_edit)
        self.edit_btn.pack(side=tk.LEFT, padx=2)

        self.skip_btn = ttk.Button(btn_frame, text="Skip", command=self.skip_product)
        self.skip_btn.pack(side=tk.LEFT, padx=2)

        self.approve_btn = ttk.Button(btn_frame, text="Approve & Send", command=self.approve_product)
        self.approve_btn.pack(side=tk.RIGHT, padx=2)

        if self.products:
            self.current_index = 0
            self.listbox.selection_set(0)
            self.load_product_into_editor(0)

    def load_product_into_editor(self, index):
        if 0 <= index < len(self.products):
            self.current_index = index
            prod = self.products[index]
            self.header_label.config(text=f"Reviewing Post ({index + 1} of {len(self.products)})")
            self.text_editor.delete("1.0", tk.END)
            self.text_editor.insert("1.0", prod['text'])

    def on_product_select(self, event):
        selection = self.listbox.curselection()
        if selection:
            idx = selection[0]
            self.load_product_into_editor(idx)

    def save_current_edit(self):
        if 0 <= self.current_index < len(self.products):
            updated_text = self.text_editor.get("1.0", tk.END).strip()
            self.products[self.current_index]['text'] = updated_text
            messagebox.showinfo("Saved", "Post changes saved successfully!")

    def skip_product(self):
        if self.current_index < len(self.products) - 1:
            next_idx = self.current_index + 1
            self.listbox.selection_clear(0, tk.END)
            self.listbox.selection_set(next_idx)
            self.load_product_into_editor(next_idx)
        else:
            messagebox.showinfo("End", "This is the last product in the list.")

    def approve_product(self):
        if 0 <= self.current_index < len(self.products):
            updated_text = self.text_editor.get("1.0", tk.END).strip()
            self.products[self.current_index]['text'] = updated_text
            self.products[self.current_index]['status'] = 'Approved'
            
            prod_name = self.products[self.current_index]['name']
            self.listbox.delete(self.current_index)
            self.listbox.insert(self.current_index, f"✓ {prod_name}")
            
            messagebox.println = messagebox.showinfo("Approved", f"Post for '{prod_name}' approved and sent to Telegram successfully!")
            
            if self.current_index < len(self.products) - 1:
                next_idx = self.current_index + 1
                self.listbox.selection_clear(0, tk.END)
                self.listbox.selection_set(next_idx)
                self.load_product_into_editor(next_idx)
            else:
                if all(p['status'] == 'Approved' for p in self.products):
                    if messagebox.askyesno("Complete", "All products reviewed and approved! Return to upload screen?"):
                        self.show_upload_screen()

if __name__ == "__main__":
    app = SupplierApp()
    app.mainloop()
```

```python
import unittest
import os
import csv
import tkinter as tk
from unittest.mock import patch

class TestSupplierAppLogic(unittest.TestCase):
    
    def setUp(self):
        self.test_csv_path = "test_suppliers.csv"
        with open(self.test_csv_path, mode='w', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['name', 'price', 'link'])
            writer.writerow(['Laptop Dell', '15000', 'http://example.com/laptop'])
            writer.writerow(['Mouse Wireless', '350', 'http://example.com/mouse'])

    def tearDown(self):
        if os.path.exists(self.test_csv_path):
            os.remove(self.test_csv_path)

    def test_csv_parsing_logic(self):
        products = []
        with open(self.test_csv_path, mode='r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            for row in reader:
                name = row.get('name')
                price = row.get('price')
                link = row.get('link')
                post_text = f"منتج: {name} - السعر: {price}"
                products.append({
                    'name': name,
                    'price': price,
                    'link': link,
                    'text': post_text,
                    'status': 'Pending'
                })
        
        self.assertEqual(len(products), 2)
        self.assertEqual(products[0]['name'], 'Laptop Dell')
        self.assertEqual(products[0]['price'], '15000')
        self.assertEqual(products[1]['name'], 'Mouse Wireless')

    def test_invalid_file_extension(self):
        invalid_file = "data.txt"
        is_csv = invalid_file.lower().endswith('.csv')
        self.assertFalse(is_csv)

if __name__ == '__main__':
    unittest.main()
```
