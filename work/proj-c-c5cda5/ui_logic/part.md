إليك منطق واجهة المستخدم (UI Logic) الذي يدير حالة المنتجات، التنقل بينها، وتحديث النصوص والحالات.

```python
import csv
import json

class TelegramBotManager:
    def __init__(self):
        self.products = []
        self.current_index = 0

    def load_csv(self, file_path):
        try:
            with open(file_path, mode='r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                self.products = [{"data": row, "post_text": f"منتج: {row.get('name', 'N/A')}\nسعر: {row.get('price', '0')}", "status": "pending"} for row in reader]
            return True
        except Exception:
            return False

    def get_current_product(self):
        if 0 <= self.current_index < len(self.products):
            return self.products[self.current_index]
        return None

    def update_post_text(self, new_text):
        if 0 <= self.current_index < len(self.products):
            self.products[self.current_index]["post_text"] = new_text

    def set_status(self, status):
        if 0 <= self.current_index < len(self.products):
            self.products[self.current_index]["status"] = status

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
```

```python
def test_telegram_manager():
    manager = TelegramBotManager()
    
    # محاكاة بيانات
    manager.products = [
        {"data": {"name": "Test1"}, "post_text": "Old Text", "status": "pending"},
        {"data": {"name": "Test2"}, "post_text": "Old Text 2", "status": "pending"}
    ]
    
    # اختبار التعديل
    manager.update_post_text("New Text")
    assert manager.get_current_product()["post_text"] == "New Text"
    
    # اختبار تغيير الحالة
    manager.set_status("approved")
    assert manager.get_current_product()["status"] == "approved"
    
    # اختبار التنقل
    assert manager.next_product() == True
    assert manager.current_index == 1
    
    print("All tests passed successfully.")

if __name__ == "__main__":
    test_telegram_manager()
```
