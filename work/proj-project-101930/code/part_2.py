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
