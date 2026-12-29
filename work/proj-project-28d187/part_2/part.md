إليك تطبيق لوحة الطلبات ومراقبة ميزانية التوكنز لدعم استئناف الدورات المنقطعة، مكتوباً بمكتبات بايثون القياسية فقط وبدون أي أجزاء مقطوعة، مع ضمان عدم تشغيل الواجهة وقت الاستيراد.

```python
import sqlite3
import tkinter as tk
from tkinter import messagebox, ttk
from datetime import datetime

class ResumeDashboardApp:
    def __init__(self, root=None):
        self.root = root
        if self.root:
            self.root.title("لوحة الطلبات ومراقبة ميزانية التوكنز - الاستئناف")
            self.root.geometry("850x650")
        
        self.conn = sqlite3.connect(":memory:")
        self.create_mock_db()
        
        if self.root:
            self.create_widgets()
            self.load_data()

    def create_mock_db(self):
        cursor = self.conn.cursor()
        cursor.execute("""
            CREATE TABLE orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_name TEXT,
                status TEXT,
                tokens_required INTEGER,
                resumed INTEGER
            )
        """)
        cursor.execute("""
            CREATE TABLE token_budget (
                id INTEGER PRIMARY KEY,
                total_budget INTEGER,
                used_tokens INTEGER
            )
        """)
        cursor.execute("""
            CREATE TABLE daily_reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp TEXT,
                event_type TEXT,
                details TEXT
            )
        """)
        
        cursor.execute("INSERT INTO token_budget (id, total_budget, used_tokens) VALUES (1, 10000, 2500)")
        cursor.execute("INSERT INTO orders (order_name, status, tokens_required, resumed) VALUES ('طلب تحليل البيانات', 'منقطع', 1500, 0)")
        cursor.execute("INSERT INTO orders (order_name, status, tokens_required, resumed) VALUES ('طلب توليد التقارير', 'نشط', 800, 0)")
        self.conn.commit()

    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding="15")
        main_frame.pack(fill=tk.BOTH, expand=True)

        budget_frame = ttk.LabelFrame(main_frame, text="ميزانية التوكنز", padding="10")
        budget_frame.pack(fill=tk.X, padx=5, pady=5)

        self.budget_label = ttk.Label(budget_frame, text="", font=("Arial", 11, "bold"))
        self.budget_label.pack(anchor=tk.W)

        orders_frame = ttk.LabelFrame(main_frame, text="قائمة الطلبات", padding="10")
        orders_frame.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        columns = ("id", "order_name", "status", "tokens_required", "resumed")
        self.tree = ttk.Treeview(orders_frame, columns=columns, show="headings")
        
        self.tree.heading("id", text="المعرف")
        self.tree.heading("order_name", text="اسم الطلب")
        self.tree.heading("status", text="الحالة")
        self.tree.heading("tokens_required", text="التوكنز المطلوبة")
        self.tree.heading("resumed", text="مؤشر الاستئناف")

        self.tree.column("id", width=50)
        self.tree.column("order_name", width=200)
        self.tree.column("status", width=100)
        self.tree.column("tokens_required", width=120)
        self.tree.column("resumed", width=120)

        self.tree.pack(fill=tk.BOTH, expand=True, side=tk.LEFT)

        scrollbar = ttk.Scrollbar(orders_frame, orient=tk.VERTICAL, command=self.tree.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.configure(yscrollcommand=scrollbar.set)

        btn_frame = ttk.Frame(main_frame, padding="10")
        btn_frame.pack(fill=tk.X, padx=5, pady=5)

        resume_btn = ttk.Button(btn_frame, text="استئناف الطلب المحدد", command=self.resume_order)
        resume_btn.pack(side=tk.LEFT, padx=5)

        report_btn = ttk.Button(btn_frame, text="عرض التقرير اليومي المختصر", command=self.show_reports)
        report_btn.pack(side=tk.LEFT, padx=5)

    def load_data(self):
        for row in self.tree.get_children():
            self.tree.delete(row)

        cursor = self.conn.cursor()
        cursor.execute("SELECT id, order_name, status, tokens_required, resumed FROM orders")
        for row in cursor.fetchall():
            resumed_text = "جارٍ الاستئناف" if row[4] == 1 else ("منقطع" if row[2] == "منقطع" else "عادي")
            self.tree.insert("", tk.END, values=(row[0], row[1], row[2], row[3], resumed_text))

        cursor.execute("SELECT total_budget, used_tokens FROM token_budget WHERE id = 1")
        budget_row = cursor.fetchone()
        if budget_row:
            total, used = budget_row
            remaining = total - used
            self.budget_label.config(text=f"إجمالي الميزانية: {total} | المستخدم: {used} | المتبقي: {remaining}")

    def resume_order(self):
        selected_item = self.tree.selection()
        if not selected_item:
            if self.root:
                messagebox.showwarning("تنبيه", "الرجاء اختيار طلب للاستئناف")
            return False

        item_values = self.tree.item(selected_item, "values")
        order_id = int(item_values[0])
        tokens_required = int(item_values[3])

        cursor = self.conn.cursor()
        cursor.execute("SELECT total_budget, used_tokens FROM token_budget WHERE id = 1")
        total_budget, used_tokens = cursor.fetchone()
        remaining_budget = total_budget - used_tokens

        if tokens_required > remaining_budget:
            if self.root:
                messagebox.showerror("خطأ ميزانية", "رصيد التوكنز الحالي لا يكفي لمتابعة الأجزاء المتبقية!")
            return False

        new_used_tokens = used_tokens + tokens_required
        cursor.execute("UPDATE token_budget SET used_tokens = ? WHERE id = 1", (new_used_tokens,))
        cursor.execute("UPDATE orders SET status = 'مستأنف وجاري', tokens_required = 0, resumed = 1 WHERE id = ?", (order_id,))
        
        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        cursor.execute("INSERT INTO daily_reports (timestamp, event_type, details) VALUES (?, ?, ?)", 
                       (timestamp, "استئناف دورة", f"تم استئناف الطلب رقم {order_id} بنجاح واستهلاك {tokens_required} توكن"))
        
        self.conn.commit()
        
        if self.root:
            self.load_data()
            messagebox.showinfo("نجاح", "تم استئناف الطلب والتحقق من الميزانية وتسجيل الحدث بنجاح")
        return True

    def show_reports(self):
        cursor = self.conn.cursor()
        cursor.execute("SELECT timestamp, event_type, details FROM daily_reports")
        reports = cursor.fetchall()
        
        report_window = tk.Toplevel(self.root) if self.root else tk.Tk()
        report_window.title("التقرير اليومي المختصر")
        report_window.geometry("600x400")
        
        rep_tree = ttk.Treeview(report_window, columns=("time", "type", "details"), show="headings")
        rep_tree.heading("time", text="الوقت")
        rep_tree.heading("type", text="نوع الحدث")
        rep_tree.heading("details", text="التفاصيل")
        rep_tree.pack(fill=tk.BOTH, expand=True, padding=10)
        
        for r in reports:
            rep_tree.insert("", tk.END, values=r)

if __name__ == "__main__":
    root = tk.Tk()
    app = ResumeDashboardApp(root)
    root.mainloop()
```

```python
import unittest
import tkinter as tk

class TestResumeDashboard(unittest.TestCase):
    def test_resume_process_and_budget(self):
        app = ResumeDashboardApp(None)
        
        cursor = app.conn.cursor()
        cursor.execute("SELECT tokens_required FROM orders WHERE id = 1")
        tokens_req = cursor.fetchone()[0]
        
        cursor.execute("SELECT total_budget, used_tokens FROM token_budget WHERE id = 1")
        total, used = cursor.fetchone()
        self.assertGreaterEqual(total - used, tokens_req)
        
        class DummyTree:
            def selection(self):
                return ('I001',)
            def item(self, item_id, column):
                return {'values': (1, 'طلب تحليل البيانات', 'منقطع', 1500, 0)}
                
        app.tree = DummyTree()
        
        result = app.resume_order()
        self.assertTrue(result)
        
        cursor.execute("SELECT resumed FROM orders WHERE id = 1")
        resumed_val = cursor.fetchone()[0]
        self.assertEqual(resumed_val, 1)
        
        cursor.execute("SELECT event_type FROM daily_reports")
        report_event = cursor.fetchone()[0]
        self.assertEqual(report_event, "استئناف دورة")

if __name__ == "__main__":
    unittest.main()
```
