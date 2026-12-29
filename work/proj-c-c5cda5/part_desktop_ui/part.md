```python
import csv
import io
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

class SupplierApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Supplier Price Manager - Telegram")
        self.geometry("850x550")
        self.minsize(800, 500)

        self.products = []
        self.current_index = 0

        self.container = ttk.Frame(self)
        self.container.pack(fill="both", expand=True)

        self.frames = {}
        for F in (UploadScreen, ReviewScreen):
            page_name = F.__name__
            frame = F(parent=self.container, controller=self)
            self.frames[page_name] = frame
            frame.grid(row=0, column=0, sticky="nsew")

        self.container.grid_rowconfigure(0, weight=1)
        self.container.grid_columnconfigure(0, weight=1)

        self.show_frame("UploadScreen")

    def show_frame(self, page_name):
        frame = self.frames[page_name]
        frame.tkraise()
        if hasattr(frame, "on_show"):
            frame.on_show()


class UploadScreen(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        title_label = ttk.Label(self, text="Upload Supplier Price File", font=("Arial", 16, "bold"))
        title_label.pack(pady=20)

        drop_frame = ttk.LabelFrame(self, text="CSV File Area", padding=(30, 30))
        drop_frame.pack(pady=10, padx=20, fill="x")

        self.info_label = ttk.Label(drop_frame, text="Select a valid CSV file to generate Telegram posts", font=("Arial", 12))
        self.info_label.pack(pady=10)

        self.browse_btn = ttk.Button(drop_frame, text="Browse File", command=self.load_file)
        self.browse_btn.pack(pady=5)

        self.progress = ttk.Progressbar(self, orient="horizontal", length=400, mode="determinate")
        self.progress.pack(pady=20)

        self.status_label = ttk.Label(self, text="Status: Waiting for file selection", font=("Arial", 10))
        self.status_label.pack(pady=10)

    def load_file(self):
        file_path = filedialog.askopenfilename(filetypes=[("CSV Files", "*.csv"), ("All Files", "*.*")])
        if not file_path:
            return

        if not file_path.endswith(".csv"):
            messagebox.showerror("Error", "Please select a valid CSV file format.")
            self.status_label.config(text="Status: Error - Invalid file format")
            return

        self.progress["value"] = 0
        self.status_label.config(text="Status: Processing file...")
        self.update_idletasks()

        try:
            with open(file_path, mode="r", encoding="utf-8") as f:
                reader = csv.DictReader(f)
                products = []
                for row in reader:
                    name = row.get("name", "Unknown Product")
                    price = row.get("price", "0")
                    link = row.get("link", "#")
                    post_text = f"🔥 {name}\n💰 Price: {price} EGP\n🔗 Buy here: {link}"
                    products.append({
                        "name": name,
                        "price": price,
                        "link": link,
                        "post": post_text,
                        "status": "Pending"
                    })

                self.progress["value"] = 50
                self.update_idletasks()

                if not products:
                    messagebox.showwarning("Warning", "The CSV file is empty or missing expected headers (name, price, link).")
                    self.status_label.config(text="Status: Empty file")
                    return

                self.controller.products = products
                self.controller.current_index = 0

                self.progress["value"] = 100
                self.status_label.config(text="Status: Success! Loading review screen...")
                self.update_idletasks()

                self.after(500, lambda: self.controller.show_frame("ReviewScreen"))

        except Exception as e:
            messagebox.showerror("Error", f"Failed to read file: {str(e)}")
            self.status_label.config(text="Status: Error during processing")


class ReviewScreen(ttk.Frame):
    def __init__(self, parent, controller):
        super().__init__(parent)
        self.controller = controller

        self.top_label = ttk.Label(self, text="Review Posts", font=("Arial", 14, "bold"))
        self.top_label.pack(pady=10)

        main_layout = ttk.Frame(self)
        main_layout.pack(fill="both", expand=True, padx=10, pady=10)

        left_frame = ttk.LabelFrame(main_layout, text="Products List", padding=10)
        left_frame.pack(side="left", fill="y", padx=5)

        self.listbox = tk.Listbox(left_frame, width=30, height=20)
        self.listbox.pack(fill="both", expand=True)
        self.listbox.bind("<<ListboxSelect>>", self.on_select_product)

        right_frame = ttk.LabelFrame(main_layout, text="Telegram Post Preview & Edit", padding=10)
        right_frame.pack(side="right", fill="both", expand=True, padx=5)

        self.text_editor = tk.Text(right_frame, height=12, width=40)
        self.text_editor.pack(fill="both", expand=True, pady=5)

        btn_frame = ttk.Frame(self)
        btn_frame.pack(pady=10)

        self.edit_btn = ttk.Button(btn_frame, text="Save Edit", command=self.save_edit)
        self.edit_btn.pack(side="left", padx=5)

        self.skip_btn = ttk.Button(btn_frame, text="Skip", command=self.skip_product)
        self.skip_btn.pack(side="left", padx=5)

        self.approve_btn = ttk.Button(btn_frame, text="Approve & Send", command=self.approve_product)
        self.approve_btn.pack(side="left", padx=5)

    def on_show(self):
        self.refresh_list()
        if self.controller.products:
            self.listbox.selection_set(self.controller.current_index)
            self.load_product(self.controller.current_index)

    def refresh_list(self):
        self.listbox.delete(0, tk.END)
        for idx, prod in enumerate(self.controller.products):
            status = prod["status"]
            display_text = f"{idx+1}. {prod['name']} ({status})"
            self.listbox.insert(tk.END, display_text)

    def load_product(self, index):
        if 0 <= index < len(self.controller.products):
            self.controller.
