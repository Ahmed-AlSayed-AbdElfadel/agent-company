```python
import unittest


class ReviewManager:
    """وحدة إدارة منطق المراجعة والتعديل لبوستات الموردين."""

    def __init__(self, items=None):
        self.items = items if items else []
        self.current_index = 0

    def add_item(self, product_id, raw_data, post_text):
        item = {
            "id": product_id,
            "raw_data": raw_data,
            "post_text": post_text,
            "status": "معلق",  # الحالات الممكنة: معلق، معتمد، متخطى
        }
        self.items.append(item)

    def get_current_item(self):
        if not self.items or self.current_index >= len(self.items):
            return None
        return self.items[self.current_index]

    def update_post_text(self, new_text):
        item = self.get_current_item()
        if item:
            item["post_text"] = new_text
            return True
        return False

    def approve_current(self):
        item = self.get_current_item()
        if item:
            item["status"] = "معتمد"
            self.next_item()
            return True
        return False

    def skip_current(self):
        item = self.get_current_item()
        if item:
            item["status"] = "متخطى"
            self.next_item()
            return True
        return False

    def next_item(self):
        if self.current_index < len(self.items):
            self.current_index += 1

    def prev_item(self):
        if self.current_index > 0:
            self.current_index -= 1

    def get_progress_summary(self):
        total = len(self.items)
        approved = sum(1 for i in self.items if i["status"] == "معتمد")
        skipped = sum(1 for i in self.items if i["status"] == "متخطى")
        pending = sum(1 for i in self.items if i["status"] == "معلق")
        return {
            "total": total,
            "approved": approved,
            "skipped": skipped,
            "pending": pending,
            "current_index": self.current_index,
        }


if __name__ == "__main__":
    pass
```

```python
import unittest


class TestReviewManager(unittest.TestCase):
    """اختبارات وحدة منطق المراجعة والتعديل لضمان دقة الحالات وتتبعها."""

    def setUp(self):
        self.manager = ReviewManager()
        self.manager.add_item("P001", {"name": "منتج 1"}, "بوست مبدئي 1")
        self.manager.add_item("P002", {"name": "منتج 2"}, "بوست مبدئي 2")

    def test_initial_state(self):
        current = self.manager.get_current_item()
        self.assertEqual(current["id"], "P001")
        self.assertEqual(current["status"], "معلق")
        self.assertEqual(current["post_text"], "بوست مبدئي 1")

    def test_update_post_text(self):
        success = self.manager.update_post_text("بوست معدل تماماً")
        self.assertTrue(success)
        self.assertEqual(
            self.manager.get_current_item()["post_text"], "بوست معدل تماماً"
        )

    def test_approve_current_item(self):
        self.manager.approve_current()
        # بعد الاعتماد ينتقل تلقائياً للمنتج التالي
        self.assertEqual(self.manager.items[0]["status"], "معتمد")
        self.assertEqual(self.manager.get_current_item()["id"], "P002")

    def test_skip_current_item(self):
        self.manager.skip_current()
        # بعد التخطي ينتقل تلقائياً للمنتج التالي
        self.assertEqual(self.manager.items[0]["status"], "متخطى")
        self.assertEqual(self.manager.get_current_item()["id"], "P002")

    def test_progress_summary(self):
        self.manager.approve_current()  # اعتماد الأول
        self.manager.skip_current()  # تخطي الثاني
        summary = self.manager.get_progress_summary()
        self.assertEqual(summary["total"], 2)
        self.assertEqual(summary["approved"], 1)
        self.assertEqual(summary["skipped"], 1)
        self.assertEqual(summary["pending"], 0)


if __name__ == "__main__":
    unittest.main()
```
