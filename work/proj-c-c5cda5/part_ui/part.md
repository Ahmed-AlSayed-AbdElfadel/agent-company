```python
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import csv

class SupplierApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Supplier Price to Telegram Poster")
        self.root.geometry("800x600")
        
        self.products = []
        self.current_index = 0
        self.post_data = [] # List of dicts with 'content' and 'status'
        
        self.main_container = ttk.Frame(self.root)
        self.main_container.pack(fill=tk.BOTH, expand=True)
        
        self.show_upload_screen()

    def show_upload_screen(self):
        for widget in self.main_container.winfo_children():
            widget.destroy()
            
        frame = ttk.Frame(self.main_container, padding=20)
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text="Upload Supplier CSV", font=("Arial", 16, "bold")).pack(pady=20)
        
        self.drop_zone = ttk.LabelFrame(frame, text="File Selection", padding=40)
        self.drop_zone.pack(fill=tk.BOTH, expand=True, pady=10)
        
        ttk.Button(self.drop_zone, text="Browse CSV File", command=self.load_csv).pack(pady=20)
        self.status_label = ttk.Label(frame, text="Status: Waiting for file")
        self.status_label.pack(pady=10)

    def load_csv(self):
        file_path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if not file_path:
            return
        
        try:
            with open(file_path, mode='r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                self.products = [row for row in reader]
            
            if not self.products:
                raise ValueError("The CSV file is empty or missing headers.")
            
            # Generate initial post content
            self.post_data = [{"content": f"Product: {p.get('name', 'N/A')}\nPrice: {p.get('price', 'N/A')}", "status": "Pending"} for p in self.products]
            self.current_index = 0
            self.show_review_screen()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load file: {str(e)}")

    def show_review_screen(self):
        for widget in self.main_container.winfo_children():
            widget.destroy()
            
        if self.current_index >= len(self.post_data):
            messagebox.showinfo("Done", "All products reviewed!")
            self.show_upload_screen()
            return

        frame = ttk.Frame(self.main_container, padding=10)
        frame.pack(fill=tk.BOTH, expand=True)
        
        ttk.Label(frame, text=f"Reviewing {self.current_index + 1} of {len(self.post_data)}").pack()
        
        self.text_area = tk.Text(frame, height=10)
        self.text_area.insert(tk.END, self.post_data[self.current_index]["content"])
        self.text_area.pack(fill=tk.BOTH, pady=10)
        
        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X)
        
        ttk.Button(btn_frame, text="Approve & Send", command=self.approve).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="Skip", command=self.next_product).pack(side=tk.LEFT, padx=5)

    def approve(self):
        self.post_data[self.current_index]["content"] = self.text_area.get("1.0", tk.END).strip()
        self.post_data[self.current_index]["status"] = "Approved"
        self.next_product()

    def next_product(self):
        self.current_index += 1
        self.show_review_screen()

if __name__ == "__main__":
    root = tk.Tk()
    app = SupplierApp(root)
    root.mainloop()
```

```python
# Unit Tests
import unittest
import tkinter as tk
from your_script_name import SupplierApp # Replace with actual filename

class TestSupplierApp(unittest.TestCase):
    def setUp(self):
        self.root = tk.Tk()
        self.app = SupplierApp(self.root)

    def test_initialization(self):
        self.assertEqual(len(self.app.products), 0)
        self.assertIsInstance(self.app.main_container, tk.Widget)

    def test_navigation_logic(self):
        self.app.post_data = [{"content": "Test", "status": "Pending"}]
        self.app.current_index = 0
        self.app.next_product()
        self.assertEqual(self.app.current_index, 1)

    def tearDown(self):
        self.root.destroy()

if __name__ == "__main__":
    unittest.main()
```
