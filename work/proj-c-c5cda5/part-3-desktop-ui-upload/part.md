```python
import tkinter as tk
from tkinter import filedialog, ttk
import unittest

class UploadScreenApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Supplier Price Upload")
        self.geometry("500x400")
        self.minsize(450, 350)
        
        self.file_path = None
        self.processed_data = []
        
        self._create_widgets()
        self._set_state_normal()

    def _create_widgets(self):
        self.title_label = tk.Label(self, text="Upload Supplier Price File", font=("Arial", 16, "bold"))
        self.title_label.pack(pady=15)

        self.drop_frame = tk.Frame(self, bg="#f0f0f0", bd=2, relief="groove")
        self.drop_frame.pack(fill="both", expand=True, padx=20, pady=10)

        self.drop_label = tk.Label(self.drop_frame, text="Drop CSV file here\nor", bg="#f0f0f0", font=("Arial", 12))
        self.drop_label.pack(pady=15)

        self.browse_button = tk.Button(self.drop_frame, text="Browse File", command=self.browse_file, width=15, bg="#007bff", fg="white", font=("Arial", 10, "bold"))
        self.browse_button.pack(pady=5)

        self.progress = ttk.Progressbar(self, orient="horizontal", length=400, mode="determinate")
        self.progress.pack(pady=10)

        self.status_label = tk.Label(self, text="Status: Waiting for file selection", font=("Arial", 10), fg="#333333")
        self.status_label.pack(pady=10)

    def _set_state_normal(self):
        self.status_label.config(text="Status: Waiting for file selection", fg="#333333")
        self.progress['value'] = 0

    def _set_state_loading(self):
        self.status_label.config(text="Status: Uploading and processing file...", fg="#007bff")
        self.progress['value'] = 50
        self.update_idletasks()

    def _set_state_success(self, filename):
        self.status_label.config(text=f"Status: Successfully uploaded ({filename})", fg="green")
        self.progress['value'] = 100
        self.update_idletasks()

    def _set_state_error(self, message):
        self.status_label.config(text=f"Status: Error - {message}", fg="red")
        self.progress['value'] = 0
        self.update_idletasks()

    def browse_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")])
        if file_path:
            self.load_file(file_path)

    def load_file(self, file_path):
        self.file_path = file_path
        self._set_state_loading()
        
        if not file_path.lower().endswith('.csv'):
            self._set_state_error("Invalid file format. Please select a CSV file.")
            return

        try:
            with open(file_path, mode='r', encoding='utf-8') as f:
                header = f.readline()
                if not header:
                    raise ValueError("File is empty.")
            
            filename = file_path.split("/")[-1].split("\\")[-1]
            self._set_state_success(filename)
        except Exception as e:
            self._set_state_error(str(e))

if __name__ == "__main__":
    app = UploadScreenApp()
    app.mainloop()
```

```python
import unittest
from unittest.mock import patch
import os
import tempfile

# Assuming UploadScreenApp is imported or defined above
class TestUploadScreenApp(unittest.TestCase):
    def setUp(self):
        self.app = UploadScreenApp()
        self.app.withdraw()  # Hide GUI window during tests

    def tearDown(self):
        self.app.destroy()

    def test_initial_state(self):
        self.assertEqual(self.app.status_label.cget("text"), "Status: Waiting for file selection")
        self.assertEqual(self.app.progress['value'], 0)

    def test_success_state(self):
        with tempfile.NamedTemporaryFile(suffix=".csv", delete=False, mode="w", encoding="utf-8") as temp:
            temp.write("name,price\nItem1,100\n")
            temp_path = temp.name

        try:
            self.app.load_file(temp_path)
            self.assertIn("Successfully uploaded", self.app.status_label.cget("text"))
            self.assertEqual(self.app.progress['value'], 100)
        finally:
            os.remove(temp_path)

    def test_error_state_invalid_format(self):
        with tempfile.NamedTemporaryFile(suffix=".txt", delete=False, mode="w", encoding="utf-8") as temp:
            temp.write("some text\n")
            temp_path = temp.name

        try:
            self.app.load_file(temp_path)
            self.assertIn("Error", self.app.status_label.cget("text"))
            self.assertEqual(self.app.progress['value'], 0)
        finally:
            os.remove(temp_path)

if __name__ == "__main__":
    unittest.main()
```
