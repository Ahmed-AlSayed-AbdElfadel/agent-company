```python
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk


class ReviewScreenApp:

    def __init__(self, root, db_connection=None):
        self.root = root
        self.root.title("Telegram Supplier Review Screen")
        self.root.geometry("900x600")

        if db_connection:
            self.conn = db_connection
        else:
            self.conn = sqlite3.connect(":memory:")

        self.setup_database()
        self.current_index = 0

        self.create_widgets()
        self.load_products()

    def setup_database(self):
        self.cursor = self.conn.cursor()
        self.cursor.execute(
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
        self.conn.commit()

        self.cursor.execute("SELECT COUNT(*) FROM products")
        if self.cursor.fetchone()[0] == 0:
            sample_data = [
                (
                    "منتج تجريبي 1",
                    "150 ج.م",
                    "http://example.com/1",
                    "pending",
                    "اسم المنتج: منتج تجريبي 1\nالسعر: 150 ج.م\nرابط الشراء: http://example.com/1",
                ),
                (
                    "منتج تجريبي 2",
                    "300 ج.م",
                    "http://example.com/2",
                    "pending",
                    "اسم المنتج: منتج تجريبي 2\nالسعر: 300 ج.م\nرابط الشراء: http://example.com/2",
                ),
                (
                    "منتج تجريبي 3",
                    "450 ج.م",
                    "http://example.com/3",
                    "pending",
                    "اسم المنتج: منتج تجريبي 3\nالسعر: 450 ج.م\nرابط الشراء: http://example.com/3",
                ),
            ]
            self.cursor.executemany(
                "INSERT INTO products (name, price, link, status, post_text) VALUES (?, ?, ?, ?, ?)",
                sample_data,
            )
            self.conn.commit()

    def create_widgets(self):
        main_layout = ttk.Frame(self.root, padding=10)
        main_layout.pack(fill=tk.BOTH, expand=True)

        left_frame = ttk.LabelFrame(
            main_layout, text="قائمة المنتجات", padding=5
        )
        left_frame.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 10))

        self.product_listbox = tk.Listbox(
            left_frame, width=30, height=28, exportselection=False
        )
        self.product_listbox.pack(fill=tk.BOTH, expand=True, pady=(0, 5))
        self.product_listbox.bind("<<ListboxSelect>>", self.on_listbox_select)

        right_frame = ttk.Frame(main_layout)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        self.header_label = ttk.Label(
            right_frame, text="مراجعة البوستات", font=("Arial", 12, "bold")
        )
        self.header_label.pack(anchor=tk.W, pady=(0, 5))

        preview_frame = ttk.LabelFrame(
            right_frame, text="معاينة البوست وتعديله", padding=5
        )
        preview_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        self.text_editor = tk.Text(preview_frame, wrap=tk.WORD, height=15)
        self.text_editor.pack(fill=tk.BOTH, expand=True, pady=(0, 5))

        btn_frame = ttk.Frame(right_frame)
        btn_frame.pack(fill=tk.X, pady=5)

        self.btn_edit = ttk.Button(
            btn_frame, text="حفظ التعديل", command=self.save_current_edit
        )
        self.btn_edit.pack(side=tk.LEFT, padx=5)

        self.btn_skip = ttk.Button(
            btn_frame, text="تخطي", command=self.skip_product
        )
        self.btn_skip.pack(side=tk.LEFT, padx=5)

        self.btn_approve = ttk.Button(
            btn_frame,
            text="اعتماد ونشر",
            command=self.approve_and_send_product,
        )
        self.btn_approve.pack(side=tk.RIGHT, padx=5)

    def load_products(self):
        self.cursor.execute("SELECT id, name, status FROM products")
        self.products = self.cursor.fetchall()

        self.product_listbox.delete(0, tk.END)
        for prod_id, name, status in self.products:
            status_text = {
                "pending": "معلق",
                "approved": "معتمد",
                "skipped": "متخطى",
            }.get(status, "معلق")
            self.product_listbox.insert(tk.END, f"{name} ({status_text})")

        if self.products:
            self.product_listbox.selection_set(self.current_index)
            self.load_product_details(self.current_index)

    def load_product_details(self, index):
        if 0 <= index < len(self.products):
            self.current_index = index
            prod_id = self.products[index][0]

            self.cursor.execute(
                "SELECT name, post_text, status FROM products WHERE id = ?",
                (prod_id,),
            )
            row = self.cursor.fetchone()
            if row:
                name, post_text, status = row
                total = len(self.products)
                self.header_label.config(
                    text=f"مراجعة البوستات ({index + 1} من {total}) - الحالة: {status}"
                )

                self.text_editor.delete("1.0", tk.END)
                self.text_editor.insert(tk.END, post_text or "")

    def on_listbox_select(self, event):
        selection = self.product_listbox.curselection()
        if selection:
            index = selection[0]
            if index != self.current_index:
                self.load_product_details(index)

    def save_current_edit(self):
        if not self.products:
            return
        prod_id = self.products[self.current_index][0]
        new_text = self.text_editor.get("1.0", tk.END).strip()

        self.cursor.execute(
            "UPDATE products SET post_text = ? WHERE id = ?",
            (new_text, prod_id),
        )
        self.conn.commit()
        messagebox.showinfo("نجاح", "تم حفظ التعديل بنجاح")
        self.load_products()

    def skip_product(self):
        if not self.products:
            return
        prod_id = self.products[self.current_index][0]

        self.cursor.execute(
            "UPDATE products SET status = 'skipped' WHERE id = ?", (prod_id,)
        )
        self.conn.commit()
        self.load_products()
        self.next_product()

    def approve_and_send_product(self):
        if not self.products:
            return
        prod_id = self.products[self.current_index][0]
        new_text = self.text_editor.get("1.0", tk.END).strip()

        self.cursor.execute(
            "UPDATE products SET status = 'approved', post_text = ? WHERE id = ?",
            (new_text, prod_id),
        )
        self.conn.commit()
        messagebox.showinfo("نجاح", "تم اعتماد البوست ونشره بنجاح!")
        self.load_products()
        self.next_product()

    def next_product(self):
        if self.current_index < len(self.products) - 1:
            self.current_index += 1
            self.product_listbox.selection_clear(0, tk.END)
            self.product_listbox.selection_set(self.current_index)
            self.load_product_details(self.current_index)


if __name__ == "__main__":
    root = tk.Tk()
    app = ReviewScreenApp(root)
    root.mainloop()
```

```python
import sqlite3
import tkinter as tk
import unittest


class TestReviewScreen(unittest.TestCase):

    def setUp(self):
        self.conn = sqlite3.connect(":memory:")
        cursor = self.conn.cursor()
        cursor.execute(
            """
            CREATE TABLE products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT,
                price TEXT,
                link TEXT,
                status TEXT DEFAULT 'pending',
                post_text TEXT
            )
        """
        )
        cursor.executemany(
            "INSERT INTO products (name, price, link, status, post_text) VALUES (?, ?, ?, ?, ?)",
            [
                ("منتج أ", "10", "link1", "pending", "بوست أ"),
                ("منتج ب", "20", "link2", "pending", "بوست ب"),
            ],
        )
        self.conn.commit()

        self.root = tk.Tk()
        from __main__ import ReviewScreenApp

        self.app = ReviewScreenApp(self.root, db_connection=self.conn)

    def tearDown(self):
        self.root.destroy()
        self.conn.close()

    def test_initial_loading(self):
        self.assertEqual(len(self.app.products), 2)
        self.assertEqual(self.app.current_index, 0)
        self.assertIn("منتج أ", self.app.product_listbox.get(0))

    def test_navigation_and_selection(self):
        self.app.load_product_details(1)
        self.assertEqual(self.app.current_index, 1)
        self.assertIn("مراجعة البوستات (2 من 2)", self.app.header_label["text"])
        editor_content = self.app.text_editor.get("1.0", tk.END).strip()
        self.assertEqual(editor_content, "بوست ب")

    def test_skip_action(self):
        self.app.skip_product()
        cursor = self.conn.cursor()
        cursor.execute("SELECT status FROM products WHERE id = 1")
        status = cursor.fetchone()[0]
        self.assertEqual(status, "skipped")

    def test_approve_action(self):
        self.app.approve_and_send_product()
        cursor = self.conn.cursor()
        cursor.execute("SELECT status FROM products WHERE id = 1")
        status = cursor.fetchone()[0]
        self.assertEqual(status, "approved")


if __name__ == "__main__":
    unittest.main()
```
