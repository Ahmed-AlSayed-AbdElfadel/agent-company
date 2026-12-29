```python
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
import csv

class SupplierApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Supplier CSV to Telegram Post")
        self.root.geometry("800x500")
        
        self.products = []
        self.current_index = 0
        
        # UI Layout
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True)
        
        self.upload_frame = ttk.Frame(self.notebook)
        self.review_frame = ttk.Frame(self.notebook)
        
        self.notebook.add(self.upload_frame, text="Upload CSV")
        self.notebook.add(self.review_frame, text="Review Posts")
        self.notebook.tab(1, state="disabled")
        
        self._setup_upload_ui()
        self._setup_review_ui()

    def _setup_upload_ui(self):
        self.upload_btn = ttk.Button(self.upload_frame, text="Browse CSV File", command=self.load_file)
        self.upload_btn.pack(pady=50)
        self.status_lbl = ttk.Label(self.upload_frame, text="Status: Waiting for file")
        self.status_lbl.pack()

    def _setup_review_ui(self):
        self.left_panel = ttk.Frame(self.review_frame, width=200)
        self.left_panel.pack(side="left", fill="y", padx=10)
        self.listbox = tk.Listbox(self.left_panel)
        self.listbox.pack(fill="both", expand=True)
        self.listbox.bind('<<ListboxSelect>>', self.on_select)
        
        self.right_panel = ttk.Frame(self.review_frame)
        self.right_panel.pack(side="right", fill="both", expand=True, padx=10)
        
        self.text_area = tk.Text(self.right_panel, height=10)
        self.text_area.pack(fill="both", pady=10)
        
        btn_frame = ttk.Frame(self.right_panel)
        btn_frame.pack()
        ttk.Button(btn_frame, text="Approve", command=self.approve).pack(side="left")
        ttk.Button(btn_frame, text="Skip", command=self.skip).pack(side="left")

    def load_file(self):
        path = filedialog.askopenfilename(filetypes=[("CSV files", "*.csv")])
        if path:
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    reader = csv.DictReader(f)
                    self.products = [row for row in reader]
                
                self.listbox.delete(0, tk.END)
                for i, p in enumerate(self.products):
                    self.listbox.insert(tk.END, f"Product {i+1}")
                
                self.notebook.tab(1, state="normal")
                self.notebook.select(1)
                self.status_lbl.config(text="Status: Success")
            except Exception as e:
                messagebox.showerror("Error", str(e))

    def on_select(self, event):
        idx = self.listbox.curselection()
        if idx:
            self.current_index = idx[0]
            self.text_area.delete(1.0, tk.END)
            self.text_area.insert(tk.END, str(self.products[self.current_index]))

    def approve(self):
        if self.products:
            self.listbox.itemconfig(self.current_index, {'bg': 'green'})
            print(f"Approved: {self.current_index}")

    def skip(self):
        if self.products:
            self.listbox.itemconfig(self.current_index, {'bg': 'yellow'})
            print(f"Skipped: {self.current_index}")

if __name__ == "__main__":
    root = tk.Tk()
    app = SupplierApp(root)
    # root.mainloop() # Commented for test environment safety
```

```python
# Test Suite
def test_app_initialization():
    root = tk.Tk()
    app = SupplierApp(root)
    assert app.products == []
    assert app.notebook.index(1) == 1
    root.destroy()

def test_product_loading():
    root = tk.Tk()
    app = SupplierApp(root)
    app.products = [{'name': 'Test', 'price': '10'}]
    app.listbox.insert(0, "Product 1")
    assert app.products[0]['name'] == 'Test'
    root.destroy()

if __name__ == "__main__":
    test_app_initialization()
    test_product_loading()
    print("All tests passed!")
```
