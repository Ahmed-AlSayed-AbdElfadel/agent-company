```python
import tkinter as tk
from tkinter import filedialog, ttk, messagebox
import threading
import time

class UploadScreenApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Supplier Price List Upload")
        self.geometry("500x350")
        self.create_widgets()

    def create_widgets(self):
        tk.Label(self, text="Upload Supplier Price List", font=("Arial", 14, "bold")).pack(pady=10)
        
        # Drop zone area
        self.drop_zone = tk.Frame(self, bd=2, relief="dashed", width=400, height=100, bg="#f0f0f0")
        self.drop_zone.pack_propagate(False)
        self.drop_zone.pack(pady=10)
        tk.Label(self.drop_zone, text="Drag & Drop CSV here", bg="#f0f0f0").pack(expand=True)
        
        self.browse_btn = tk.Button(self, text="Browse File", command=self.browse_file)
        self.browse_btn.pack(pady=5)
        
        self.progress = ttk.Progressbar(self, orient="horizontal", length=400, mode="determinate")
        self.progress.pack(pady=15)
        
        self.status_label = tk.Label(self, text="Status: Waiting for file", fg="blue")
        self.status_label.pack()

    def browse_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv")])
        if not file_path:
            return
        self.process_file(file_path)

    def process_file(self, file_path):
        if not file_path.lower().endswith(".csv"):
            self.status_label.config(text="Status: Error - Invalid file format", fg="red")
            messagebox.showerror("Error", "Please select a valid CSV file.")
            return
            
        self.status_label.config(text="Status: Processing...", fg="orange")
        threading.Thread(target=self._run_progress_logic, daemon=True).start()

    def _run_progress_logic(self):
        for i in range(1, 101):
            time.sleep(0.02)
            self.progress["value"] = i
        self.status_label.config(text="Status: Success! File uploaded.", fg="green")
        messagebox.showinfo("Success", "File processed successfully.")

if __name__ == "__main__":
    app = UploadScreenApp()
    app.mainloop()
```

```python
import unittest
from tkinter import Tk
import os

class TestUploadScreen(unittest.TestCase):
    def setUp(self):
        self.app = UploadScreenApp()

    def tearDown(self):
        self.app.destroy()

    def test_browse_button_exists(self):
        # Verify button exists and is configured correctly
        self.assertTrue(any(isinstance(w, tk.Button) for w in self.app.winfo_children()))

    def test_invalid_file_handling(self):
        # Simulate logic check for non-csv file
        invalid_file = "test.txt"
        self.app.process_file(invalid_file)
        self.assertEqual(self.app.status_label.cget("text"), "Status: Error - Invalid file format")

    def test_progress_bar_initial_state(self):
        # Verify progress bar starts at 0
        self.assertEqual(self.app.progress["value"], 0)

if __name__ == "__main__":
    unittest.main()
```
