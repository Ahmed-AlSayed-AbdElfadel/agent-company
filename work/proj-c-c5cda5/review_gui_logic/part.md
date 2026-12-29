```python
import tkinter as tk
from tkinter import messagebox
import unittest

class ReviewManager:
    def __init__(self, products=None):
        self.products = []
        if products:
            for p in products:
                self.add_product(p)
        self.current_index = 0

    def add_product(self, product_data):
        item = {
            'data': product_data,
            'status': 'جديد',
            'post_text': self._generate_default_text(product_data)
        }
        self.products.append(item)

    def _generate_default_text(self, data):
        name = data.get('name', 'منتج غير معروف')
        price = data.get('price', '0')
        link = data.get('link', 'غير متوفر')
        return f"اسم المنتج: {name}\nالسعر: {price} ج.م\nرابط الشراء: {link}"

    def get_current_product(self):
        if not self.products or self.current_index >= len(self.products):
            return None
        return self.products[self.current_index]

    def update_current_text(self, new_text):
        current = self.get_current_product()
        if current:
            current['post_text'] = new_text
            return True
        return False

    def approve_current(self):
        current = self.get_current_product()
        if current:
            current['status'] = 'معتمد'
            self.next_product()
            return True
        return False

    def skip_current(self):
        current = self.get_current_product()
        if current:
            current['status'] = 'متخطى'
            self.next_product()
            return True
        return False

    def next_product(self):
        if self.current_index < len(self.products) - 1:
            self.current_index += 1
            return True
        return False

    def prev_product(self):
        if self.current_index > 0:
            self.current_index -= 1
            return True
        return False


class ReviewApp(tk.Tk):
    def __init__(self, manager):
        super().__init__()
        self.manager = manager
        self.title("مراجعة البوستات")
        self.geometry("500x400")

        self.label = tk.Label(self, text="مراجعة البوستات")
        self.label.pack(pady=10)

        self.text_area = tk.Text(self, height=10, width=50)
        self.text_area.pack(pady=10)

        btn_frame = tk.Frame(self)
        btn_frame.pack(pady=10)

        self.approve_btn = tk.Button(btn_frame, text="اعتماد ونشر", command=self.on_approve)
        self.approve_btn.pack(side=tk.LEFT, padx=5)

        self.skip_btn = tk.Button(btn_frame, text="تخطي", command=self.on_skip)
        self.skip_btn.pack(side=tk.LEFT, padx=5)

        self.load_current()

    def load_current(self):
        current = self.manager.get_current_product()
        self.text_area.delete("1.0", tk.END)
        if current:
            self.text_area.insert(tk.END, current['post_text'])
            self.approve_btn.config(state=tk.NORMAL)
            self.skip_btn.config(state=tk.NORMAL)
        else:
            self.text_area.insert(tk.END, "انتهت المنتجات.")
            self.approve_btn.config(state=tk.DISABLED)
            self.skip_btn.config(state=tk.DISABLED)

    def on_approve(self):
        text = self.text_area.get("1.0", tk.END).strip()
        self.manager.update_current_text(text)
        self.manager.approve_current()
        self.load_current()

    def on_skip(self):
        text = self.text_area.get("1.0", tk.END).strip()
        self.manager.update_current_text(text)
        self.manager.skip_current()
        self.load_current()


if __name__ == "__main__":
    sample_data = [
        {'name': 'منتج تجريبي 1', 'price': '150', 'link': 'http://example.com/1'},
        {'name': 'منتج تجريبي 2', 'price': '300', 'link': 'http://example.com/2'}
    ]
    manager = ReviewManager(sample_data)
    app = ReviewApp(manager)
    app.mainloop()
```

```python
import unittest

class TestReviewManager(unittest.TestCase):
    def setUp(self):
        self.sample_data = [
            {'name': 'منتج أ', 'price': '100', 'link': 'link1'},
            {'name': 'منتج ب', 'price': '200', 'link': 'link2'}
        ]
        self.manager = ReviewManager(self.sample_data)

    def test_initial_state(self):
        current = self.manager.get_current_product()
        self.assertEqual(current['status'], 'جديد')
        self.assertIn('منتج أ', current['post_text'])

    def test_update_text(self):
        new_text = "نص معدل تماماً"
        self.manager.update_current_text(new_text)
        current = self.manager.get_current_product()
        self.assertEqual(current['post_text'], new_text)

    def test_approve_product(self):
        self.manager.approve_current()
        # بعد الاعتماد ينتقل للمنتج التالي، فالمنتج الأول يجب أن يصبح معتمداً
        self.assertEqual(self.manager.products[0]['status'], 'معتمد')
        # ويصبح المؤشر عند المنتج الثاني
        self.assertEqual(self.manager.current_index, 1)

    def test_skip_product(self):
        self.manager.skip_current()
        # بعد التخطي ينتقل للمنتج التالي، فالمنتج الأول يجب أن يصبح متخطى
        self.assertEqual(self.manager.products[0]['status'], 'متخطى')
        self.assertEqual(self.manager.current_index, 1)

if __name__ == '__main__':
    unittest.main()
```
