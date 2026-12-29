```python
import csv
import os
import sqlite3
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

DB_NAME = "supplier_prices.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT,
            price TEXT,
            link TEXT,
            status TEXT DEFAULT 'pending',
            post_text TEXT
        )
        """
    )
    conn.commit()
    conn.close()

def parse_csv_data(file_path):
    products = []
    with open(file_path, mode="r", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            name = row.get("name", "Unknown Product")
            price = row.get("price", "0")
            link = row.get("link", "https://t.example.com")
            post_text = f"🔥 {name}\n💰 Price: {price} EGP\n🔗 Link: {link}"
            products.append((name, price, link, "pending", post_text))
    return products

def save_products_to_db(products):
    conn = sqlite3.connect(DB_NAME)
    cursor = conn.cursor()
    cursor.execute("DELETE FROM products")
    cursor.executemany(
        """
        INSERT INTO products (name, price, link, status, post_text)
        VALUES (?, ?, ?, ?, ?)
        """,
        products,
    )
    conn.commit()
    conn.close()

class SupplierApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Supplier Price to Telegram Publisher")
        self.geometry("750x500")
        self.minsize(650, 450)

        init_db()

        self.container = ttk.Frame(self)
        self.container.pack(fill="both", expand=True)
        self.container.rowconfigure(0, weight=1)
        self.container.columnconfigure(0, weight=1)

        self.frames = {}
        for F in (UploadScreen, ReviewScreen):
            frame = F(parent=self.container, controller=self)
            self.frames[F.__name__] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.show_frame("UploadScreen")

    def show_frame(self, page_name):
        frame = self.frames[page_name]
        if hasattr(frame, "on_show"):
            frame.on_show()
        frame.tkraise()

class UploadScreen(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        title_label = ttk.Label(self, text="Upload Supplier CSV File", font=("Arial", 16, "bold"))
        title_label.pack(pady=20)

        self.drop_frame = ttk.LabelFrame(self, text="Drop Zone / Selection", padding=30)
        self.drop_frame.pack(padx=20, pady=20, fill="x")

        self.lbl_instruction = ttk.Label(self.drop_frame, text="Select your supplier CSV file to generate posts", font=("Arial", 11))
        self.lbl_instruction.pack(pady=10)

        self.btn_browse = ttk.Button(self.drop_frame, text="Browse File", command=self.browse_file)
        self.btn_browse.pack(pady=10)

        self.status_label = ttk.Label(self, text="Status: Waiting for file selection", font=("Arial", 10, "italic"))
        self.status_label.pack(pady=10)

    def browse_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")])
        if file_path:
            try:
                products = parse_csv_data(file_path)
                if not products:
                    messagebox.showerror("Error", "CSV file is empty or formatted incorrectly.")
                    return
                save_products_to_db(products)
                self.status_label.config(text="Status: Success! Loading review screen...")
                self.controller.show_frame("ReviewScreen")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to process file: {str(e)}")
                self.status_label.config(text="Status: Error processing file")

class ReviewScreen(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller
        self.products = []
        self.current_index = 0

        self.top_label = ttk.Label(self, text="Review Posts", font=("Arial", 14, "bold"))
        self.top_label.pack(pady=10)

        main_layout = ttk.Frame(self)
        main_layout.pack(fill="both", expand=True, padx=10, pady=10)
        main_layout.columnconfigure(1, weight=1)
        main_layout.rowconfigure(0, weight=1)

        self.listbox = tk.Listbox(main_layout, width=25)
        self.listbox.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        self.listbox.bind('<<ListboxSelect>>', self.on_select_product)

        preview_frame = ttk.LabelFrame(main_layout, text="Telegram Post Preview", padding=10)
        preview_frame.grid(row=0, column=1, sticky="nsew")
        preview_frame.rowconfigure(0, weight=1)
        preview_frame.columnconfigure(0, weight=1)

        self.text_preview = tk.Text(preview_frame, wrap="word", font=("Arial", 11))
        self.text_preview.grid(row=0, column=0, sticky="nsew")

        btn_frame = ttk.Frame(self)
        btn_frame.pack(fill="x", pady=10)

        self.btn_skip = ttk.Button(btn_frame, text="Skip", command=self.skip_product)
        self.btn_skip.pack(side="left", padx=5)

        self.btn_approve = ttk.Button(btn_frame, text="Approve & Send", command=self.approve_product)
        self.btn_approve.pack(side="right", padx=5)

    def on_show(self):
        self.load_products()

    def load_products(self):
        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, price, link, status, post_text FROM products")
        self.products = cursor.fetchall()
        conn.close()

        self.listbox.delete(0, tk.END)
        for prod in self.products:
            status_mark = "✓" if prod[4] == "approved" else ("-" if prod[4] == "skipped" else "•")
            self.listbox.insert(tk.END, f"[{status_mark}] {prod[1]}")

        if self.products:
            self.current_index = 0
            self.show_product(self.current_index)

    def show_product(self, index):
        if 0 <= index < len(self.products):
            self.current_index = index
            self.listbox.selection_clear(0, tk.END)
            self.listbox.selection_set(index)
            self.listbox.see(index)
            
            prod = self.products[index]
            self.top_label.config(text=f"Reviewing Posts ({index + 1} of {len(self.products)})")
            self.text_preview.delete("1.0", tk.END)
            self.text_preview.insert("1.0", prod[5])

    def on_select_product(self, event):
        selection = self.listbox.curselection()
        if selection:
            self.show_product(selection[0])

    def update_status(self, new_status):
        if not self.products:
            return
        prod_id = self.products[self.current_index][0]
        new_text = self.text_preview.get("1.0", "end-1c")

        conn = sqlite3.connect(DB_NAME)
        cursor = conn.cursor()
        cursor.execute("UPDATE products SET status = ?, post_text = ? WHERE id = ?", (new_status, new_text, prod_id))
        conn.commit()
        conn.close()

        self.load_products()
        if self.current_index < len(self.products) - 1:
            self.show_product(self.current_index + 1)

    def approve_product(self):
        self.update_status("approved")

    def skip_product(self):
        self.update_status("skipped")

if __name__ == "__main__":
    app = SupplierApp()
    app.mainloop()
```

```python
import unittest
import os
import csv
import tkinter as tk
from app_script import SupplierApp, parse_csv_data, save_products_to_db, DB_NAME, init_db

class TestSupplierAppUI(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        init_db()
        cls.test_csv = "test_suppliers.csv"
        with open(cls.test_csv, "w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["name", "price", "link"])
            writer.writerow(["Test Product A", "150", "http://test.com/a"])
            writer.writerow(["Test Product B", "250", "http://test.com/b"])

    @classmethod
    def tearDownClass(cls):
        if os.path.exists(cls.test_csv):
            os.remove(cls.test_csv)
        if os.path.exists(DB_NAME):
            os.remove(DB_NAME)

    def setUp(self):
        self.app = SupplierApp()
        self.app.withdraw()

    def tearDown(self):
        self.app.destroy()

    def test_csv_parsing_and_db_save(self):
        products = parse_csv_data(self.test_csv)
        self.assertEqual(len(products), 2)
        self.assertEqual(products[0][0], "Test Product A")
        
        save_products_to_db(products)
        
        upload_screen = self.app.frames["UploadScreen"]
        review_screen = self.app.frames["ReviewScreen"]
        
        upload_screen.controller.show_frame("ReviewScreen")
        self.assertEqual(len(review_screen.products), 2)
        self.assertEqual(review_screen.products[0][1], "Test Product A")

if __name__ == "__main__":
    unittest.main()
```
