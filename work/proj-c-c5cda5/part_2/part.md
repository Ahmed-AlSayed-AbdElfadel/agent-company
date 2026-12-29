```python
import csv
import os
import sqlite3
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import unittest


class SupplierAppModel:

    def __init__(self, db_path=":memory:"):
        self.conn = sqlite3.connect(db_path)
        self.create_tables()

    def create_tables(self):
        cursor = self.conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price TEXT NOT NULL,
                link TEXT NOT NULL,
                status TEXT DEFAULT 'pending'
            )
        """
        )
        self.conn.commit()

    def parse_and_save_csv(self, file_path):
        cursor = self.conn.cursor()
        cursor.execute("DELETE FROM products")

        try:
            with open(file_path, mode="r", encoding="utf-8-sig") as f:
                reader = csv.DictReader(f)
                required_fields = {"name", "price", "link"}
                if not reader.fieldnames or not required_fields.issubset(
                    set(reader.fieldnames)
                ):
                    return (
                        False,
                        "Invalid CSV headers. Required: name, price, link",
                    )

                count = 0
                for row in reader:
                    name = row.get("name", "").strip()
                    price = row.get("price", "").strip()
                    link = row.get("link", "").strip()
                    if name and price and link:
                        cursor.execute(
                            "INSERT INTO products (name, price, link, status) VALUES (?, ?, ?, 'pending')",
                            (name, price, link),
                        )
                        count += 1

                self.conn.commit()
                if count == 0:
                    return False, "CSV file is empty or missing valid rows."
                return True, count
        except Exception as e:
            return False, str(e)


class UploadScreen(tk.Toplevel):

    def __init__(self, parent=None, model=None, on_success_callback=None):
        super().__init__(parent)
        self.title("Upload Supplier Prices")
        self.geometry("500x400")
        self.model = model if model else SupplierAppModel()
        self.on_success_callback = on_success_callback

        self.create_widgets()
        self.set_state("normal")

    def create_widgets(self):
        self.main_frame = ttk.Frame(self, padding=20)
        self.main_frame.pack(fill=tk.BOTH, expand=True)

        self.title_label = ttk.Label(
            self.main_frame, text="Upload Supplier CSV", font=("Arial", 16, "bold")
        )
        self.title_label.pack(pady=10)

        self.drop_zone = tk.Label(
            self.main_frame,
            text="[ Drag & Drop CSV File Here ]\nor",
            relief="groove",
            bg="#f0f0f0",
            font=("Arial", 11),
            height=5,
        )
        self.drop_zone.pack(fill=tk.X, pady=10)
        self.drop_zone.bind("<Button-1>", lambda e: self.browse_file())

        self.browse_btn = ttk.Button(
            self.main_frame, text="Browse File", command=self.browse_file
        )
        self.browse_btn.pack(pady=5)

        self.progress = ttk.Progressbar(
            self.main_frame, orient="horizontal", length=400, mode="determinate"
        )
        self.progress.pack(pady=15)

        self.status_label = ttk.Label(
            self.main_frame, text="Status: Waiting for file selection", font=("Arial", 10)
        )
        self.status_label.pack(pady=5)

    def set_state(self, state_name, message=""):
        if state_name == "normal":
            self.status_label.config(
                text="Status: Waiting for file selection", foreground="black"
            )
            self.progress["value"] = 0
            self.browse_btn.config(state=tk.NORMAL)
        elif state_name == "empty":
            self.status_label.config(text=message or "Status: File is empty", foreground="orange")
            self.progress["value"] = 0
            self.browse_btn.config(state=tk.NORMAL)
        elif state_name == "loading":
            self.status_label.config(text="Status: Processing file...", foreground="blue")
            self.progress["value"] = 50
            self.browse_btn.config(state=tk.DISABLED)
        elif state_name == "error":
            self.status_label.config(
                text=f"Error: {message}", foreground="red"
            )
            self.progress["value"] = 0
            self.browse_btn.config(state=tk.NORMAL)
        elif state_name == "success":
            self.status_label.config(
                text=f"Success: {message}", foreground="green"
            )
            self.progress["value"] = 100
            self.browse_btn.config(state=tk.NORMAL)

    def browse_file(self):
        file_path = filedialog.askopenfilename(
            filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")]
        )
        if file_path:
            self.process_file(file_path)

    def process_file(self, file_path):
        if not file_path.endswith(".csv"):
            self.set_state("error", "Invalid file format. Please select a CSV file.")
            return

        self.set_state("loading")
        self.update_idletasks()

        success, result = self.model.parse_and_save_csv(file_path)
        if success:
            self.set_state("success", f"Imported {result} products successfully.")
            if self.on_success_callback:
                self.after(500, self.on_success_callback)
        else:
            self.set_state("error", result)


if __name__ == "__main__":
    root = tk.Tk()
    root.withdraw()
    app = UploadScreen(parent=root, on_success_callback=lambda: print("Transition triggered!"))
    root.mainloop()
```

```python
import unittest
import tkinter as tk
import os
import tempfile

class TestUploadScreenAndModel(unittest.TestCase):

    def setUp(self):
        self.root = tk.Tk()
        self.root.withdraw()
        self.model = SupplierAppModel(db_path=":memory:")
        self.transition_called = False

        def mock_callback():
            self.transition_called = True

        self.screen = UploadScreen(parent=self.root, model=self.model, on_success_callback=mock_callback)

    def tearDown(self):
        self.screen.destroy()
        self.root.destroy()

    def test_model_csv_parsing(self):
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv', encoding='utf-8') as f:
            f.write("name,price,link\nProduct A,100,http://example.com/a\nProduct B,200,http://example.com/b")
            temp_path = f.name

        try:
            success, count = self.model.parse_and_save_csv(temp_path)
            self.assertTrue(success)
            self.assertEqual(count, 2)
        finally:
            os.remove(temp_path)

    def test_invalid_csv_format(self):
        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv', encoding='utf-8') as f:
            f.write("wrong,headers\n1,2")
            temp_path = f.name

        try:
            success, msg = self.model.parse_and_save_csv(temp_path)
            self.assertFalse(success)
            self.assertIn("Invalid CSV headers", msg)
        finally:
            os.remove(temp_path)

    def test_screen_states_and_transition(self):
        self.screen.set_state("normal")
        self.assertEqual(self.screen.progress["value"], 0)

        self.screen.set_state("loading")
        self.assertEqual(self.screen.progress["value"], 50)

        self.screen.set_state("error", "Test Error")
        self.assertEqual(self.screen.progress["value"], 0)

        with tempfile.NamedTemporaryFile(mode='w', delete=False, suffix='.csv', encoding='utf-8') as f:
            f.write("name,price,link\nItem X,50,http://example.com/x")
            temp_path = f.name

        try:
            self.screen.process_file(temp_path)
            self.assertEqual(self.screen.progress["value"], 100)
            self.root.update_idletasks()
            self.assertTrue(self.transition_called)
        finally:
            os.remove(temp_path)

if __name__ == "__main__":
    unittest.main()
```
