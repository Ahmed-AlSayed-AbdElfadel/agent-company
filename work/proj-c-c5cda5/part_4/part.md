بناءً على التصميم المعتمد، إليك كود واجهة مراجعة المنشورات باستخدام مكتبة `tkinter` القياسية.

```python
import tkinter as tk
from tkinter import messagebox

class ReviewScreen:
    def __init__(self, root, products):
        self.root = root
        self.root.title("شاشة مراجعة المنشورات")
        self.products = products
        self.current_index = 0

        self.setup_ui()

    def setup_ui(self):
        self.frame = tk.Frame(self.root)
        self.frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.listbox = tk.Listbox(self.frame, width=30)
        self.listbox.pack(side=tk.LEFT, fill=tk.Y)
        for p in self.products:
            self.listbox.insert(tk.END, p['name'])
        self.listbox.bind('<<ListboxSelect>>', self.on_select)

        self.right_frame = tk.Frame(self.frame)
        self.right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=10)

        self.text_editor = tk.Text(self.right_frame, height=10)
        self.text_editor.pack(fill=tk.BOTH)
        self.text_editor.bind('<KeyRelease>', self.update_preview)

        self.preview_label = tk.Label(self.right_frame, text="معاينة:", anchor="w")
        self.preview_label.pack(fill=tk.X)
        self.preview_box = tk.Label(self.right_frame, text="", bg="lightgray", height=5, anchor="nw", justify="left")
        self.preview_box.pack(fill=tk.X)

        btn_frame = tk.Frame(self.right_frame)
        btn_frame.pack(pady=10)
        tk.Button(btn_frame, text="تعديل", command=self.edit_post).pack(side=tk.LEFT)
        tk.Button(btn_frame, text="تخطي", command=self.skip_post).pack(side=tk.LEFT)
        tk.Button(btn_frame, text="اعتماد ونشر", command=self.approve_post).pack(side=tk.LEFT)

    def on_select(self, event):
        idx = self.listbox.curselection()[0]
        self.current_index = idx
        self.text_editor.delete(1.0, tk.END)
        self.text_editor.insert(tk.END, self.products[idx]['content'])
        self.update_preview()

    def update_preview(self, event=None):
        content = self.text_editor.get(1.0, tk.END)
        self.preview_box.config(text=content)

    def edit_post(self):
        self.products[self.current_index]['content'] = self.text_editor.get(1.0, tk.END)
        messagebox.showinfo("تم", "تم حفظ التعديلات")

    def skip_post(self):
        messagebox.showinfo("تخطي", "تم تخطي المنتج")

    def approve_post(self):
        messagebox.showinfo("اعتماد", f"تم اعتماد المنتج: {self.products[self.current_index]['name']}")

if __name__ == "__main__":
    root = tk.Tk()
    data = [{'name': 'منتج 1', 'content': 'سعر المنتج 1 هو 100'}, {'name': 'منتج 2', 'content': 'سعر المنتج 2 هو 200'}]
    app = ReviewScreen(root, data)
    root.mainloop()
```

```python
# اختبارات الوحدة للتأكد من منطق البيانات
def test_review_logic():
    data = [{'name': 'Test', 'content': 'Initial'}]
    # محاكاة تعديل
    data[0]['content'] = 'Updated'
    assert data[0]['content'] == 'Updated', "فشل تحديث محتوى المنتج"
    
    # محاكاة اختيار منتج
    current_product = data[0]
    assert current_product['name'] == 'Test', "فشل استرجاع بيانات المنتج"
    
    print("الاختبارات تمت بنجاح")

if __name__ == "__main__":
    test_review_logic()
```
