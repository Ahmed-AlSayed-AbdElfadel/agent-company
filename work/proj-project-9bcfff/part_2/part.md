إليك كود بايثون نظيف ومعياري باستخدام المكتبات القياسية فقط (json و os) لحفظ واستئناف حالة المهام على نظام ويندوز، بحيث يضمن عدم تجاوز 80 سطرًا واحتوائه على دالة واحدة رئيسية مع اختباراتها.

```python
import json
import os

def manage_task_state(task_id, step_index=None, state_file="task_state.json"):
    if step_index is not None:
        state = {"task_id": task_id, "last_step": step_index}
        with open(state_file, "w", encoding="utf-8") as f:
            json.dump(state, f, ensure_ascii=False)
        return step_index
    
    if os.path.exists(state_file):
        with open(state_file, "r", encoding="utf-8") as f:
            state = json.load(f)
            if state.get("task_id") == task_id:
                return state.get("last_step", 0)
    
    return 0

if __name__ == "__main__":
    test_file = "test_state.json"
    
    manage_task_state("task_123", step_index=3, state_file=test_file)
    resumed_step = manage_task_state("task_123", state_file=test_file)
    
    assert resumed_step == 3, f"المتوقع 3 ولكن النتيجة كانت {resumed_step}"
    
    fresh_step = manage_task_state("task_999", state_file=test_file)
    assert fresh_step == 0, f"المتوقع 0 ولكن النتيجة كانت {fresh_step}"
    
    if os.path.exists(test_file):
        os.remove(test_file)
    
    print("تم اجتياز الاختبارات بنجاح!")
```
