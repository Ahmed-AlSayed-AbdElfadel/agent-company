ده كود بايثون كامل وشغال بمكتبات بايثون القياسية بس (`json` و `os`) لحفظ واستعادة حالة تقدم الدورة، بحيث تبدأ من آخر نقطة ناجحة من غير إعادة الأجزاء المكتملة.

```python
import json
import os

class CourseProgressManager:
    def __init__(self, state_file="course_state.json"):
        self.state_file = state_file

    def save_progress(self, completed_parts):
        data = {"completed_parts": completed_parts}
        with open(self.state_file, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=4)

    def load_progress(self):
        if not os.path.exists(self.state_file):
            return []
        try:
            with open(self.state_file, "r", encoding="utf-8") as f:
                data = json.load(f)
                return data.get("completed_parts", [])
        except json.JSONDecodeError:
            return []

    def get_next_part(self, all_parts):
        completed = self.load_progress()
        for part in all_parts:
            if part not in completed:
                return part
        return None

    def complete_part(self, part_name, all_parts):
        completed = self.load_progress()
        if part_name not in completed:
            completed.append(part_name)
            self.save_progress(completed)
```

ده بلوك الاختبارات للتأكد من تطابق معايير القبول:

```python
import os

def run_tests():
    test_file = "test_state.json"
    manager = CourseProgressManager(state_file=test_file)
    
    if os.path.exists(test_file):
        os.remove(test_file)

    all_parts = ["part_1", "part_2", "part_3", "part_4"]

    assert manager.get_next_part(all_parts) == "part_1"

    manager.complete_part("part_1", all_parts)
    assert manager.load_progress() == ["part_1"]
    assert manager.get_next_part(all_parts) == "part_2"

    manager.complete_part("part_2", all_parts)
    
    manager_restarted = CourseProgressManager(state_file=test_file)
    assert manager_restarted.load_progress() == ["part_1", "part_2"]
    assert manager_restarted.get_next_part(all_parts) == "part_3"

    if os.path.exists(test_file):
        os.remove(test_file)
    
    print("جميع الاختبارات تمت بنجاح!")

if __name__ == "__main__":
    run_tests()
```
