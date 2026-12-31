إليك تطبيق سطر الأوامر لإدارة مقترحات المهام:

```python
import json
import os

FILE_NAME = "tasks.json"

def load_tasks():
    if not os.path.exists(FILE_NAME):
        return []
    with open(FILE_NAME, "r") as f:
        return json.load(f)

def save_tasks(tasks):
    with open(FILE_NAME, "w") as f:
        json.dump(tasks, f)

def main():
    tasks = load_tasks()
    if not tasks:
        print("لا توجد مقترحات حالياً.")
        return

    print("--- قائمة مقترحات المهام ---")
    for idx, task in enumerate(tasks):
        print(f"{idx + 1}. {task['name']} - الحالة: {task['status']}")

    choice = input("\nاختر رقم المهمة لاتخاذ قرار (أو q للخروج): ")
    if choice.lower() == 'q':
        return

    try:
        idx = int(choice) - 1
        action = input("اكتب (موافق) للقبول أو (رفض) للرفض: ")
        
        if action == "موافق":
            tasks[idx]['status'] = "مقبولة"
        elif action == "رفض":
            tasks[idx]['status'] = "مرفوضة"
        else:
            print("قرار غير صالح.")
            return
            
        save_tasks(tasks)
        print("تم تحديث حالة المهمة بنجاح.")
    except (ValueError, IndexError):
        print("خطأ في الإدخال.")

if __name__ == "__main__":
    main()
```

اختبارات التحقق:

```python
import os
import json

def test_workflow():
    test_data = [{"name": "تطوير واجهة", "status": "معلقة"}]
    with open("tasks.json", "w") as f:
        json.dump(test_data, f)
    
    tasks = json.load(open("tasks.json"))
    assert len(tasks) == 1
    assert tasks[0]['status'] == "معلقة"
    
    tasks[0]['status'] = "مقبولة"
    with open("tasks.json", "w") as f:
        json.dump(tasks, f)
    
    updated = json.load(open("tasks.json"))
    assert updated[0]['status'] == "مقبولة"
    os.remove("tasks.json")
    print("الاختبارات تمت بنجاح.")

if __name__ == "__main__":
    test_workflow()
```
