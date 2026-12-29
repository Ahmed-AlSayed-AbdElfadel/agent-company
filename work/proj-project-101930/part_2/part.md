دي دالة بايثون مستقلة لحساب استهلاك التوكنز وإرسال تنبيه في حال تجاوز 80% من السقف المسموح به، ومكتوبة بمكتبات بايثون القياسية بس.

```python
def check_token_usage(agents_data):
    alerts = []
    for agent, data in agents_data.items():
        spent = data.get("spent", 0)
        limit = data.get("limit", 100)
        if limit > 0:
            percentage = (spent / limit) * 100
            if percentage >= 80:
                alerts.append({
                    "agent": agent,
                    "spent": spent,
                    "limit": limit,
                    "percentage": round(percentage, 2),
                    "warning": "تنبيه: تجاوز الاستهلاك 80% من السقف المسموح به!"
                })
    return alerts


if __name__ == "__main__":
    sample_data = {
        "agent_1": {"spent": 850, "limit": 1000},
        "agent_2": {"spent": 400, "limit": 1000},
        "agent_3": {"spent": 900, "limit": 1000}
    }
    print(check_token_usage(sample_data))
```

ودا بلوك الاختبارات للتأكد من شغلك:

```python
def test_check_token_usage():
    data = {
        "agent_normal": {"spent": 50, "limit": 100},
        "agent_warning": {"spent": 82, "limit": 100},
        "agent_exact": {"spent": 80, "limit": 100}
    }
    
    result = check_token_usage(data)
    
    assert len(result) == 2
    assert result[0]["agent"] == "agent_warning"
    assert result[1]["agent"] == "agent_exact"
    print("كل الاختبارات عدت بنجاح!")

if __name__ == "__main__":
    test_check_token_usage()
```
