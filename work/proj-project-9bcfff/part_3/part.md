كود وحدة تتبع ومراقبة استهلاك التوكِنز اليومي للوكلاء مع نظام تنبيهات، مبني باستخدام مكتبات بايثون القياسية فقط وبدون تجاوز 80 سطرًا.

```python
import sqlite3
from datetime import date

class TokenBudgetMonitor:
    def __init__(self, db_path=":memory:", daily_limit=10000):
        self.conn = sqlite3.connect(db_path)
        self.daily_limit = daily_limit
        self._init_db()

    def _init_db(self):
        with self.conn:
            self.conn.execute("""
                CREATE TABLE IF NOT EXISTS token_usage (
                    agent_id TEXT,
                    usage_date TEXT,
                    tokens INTEGER,
                    PRIMARY KEY (agent_id, usage_date)
                )
            """)

    def add_usage(self, agent_id, tokens):
        today = str(date.today())
        with self.conn:
            self.conn.execute("""
                INSERT INTO token_usage (agent_id, usage_date, tokens)
                VALUES (?, ?, ?)
                ON CONFLICT(agent_id, usage_date) 
                DO UPDATE SET tokens = tokens + ?
            """, (agent_id, today, tokens, tokens))
        return self.check_alert(agent_id)

    def get_usage(self, agent_id):
        today = str(date.today())
        cursor = self.conn.execute(
            "SELECT tokens FROM token_usage WHERE agent_id = ? AND usage_date = ?",
            (agent_id, today)
        )
        row = cursor.fetchone()
        return row[0] if row else 0

    def check_alert(self, agent_id):
        current_usage = self.get_usage(agent_id)
        percentage = (current_usage / self.daily_limit) * 100
        
        if percentage >= 90:
            return f"تنبيه حرج: الوكيل {agent_id} استهلك {percentage:.1f}% من السقف اليومي!"
        elif percentage >= 75:
            return f"تنبيه تحذيري: الوكيل {agent_id} اقترب من الحد الأقصى ({percentage:.1f}%)."
        return f"الوضع طبيعي للوكيل {agent_id} الاستهلاك الحالي: {current_usage} توكن."
```

اختبارات التحقق:

```python
import unittest

class TestTokenBudgetMonitor(unittest.TestCase):
    def test_budget_tracking_and_alerts(self):
        monitor = TokenBudgetMonitor(daily_limit=1000)
        
        msg1 = monitor.add_usage("agent_alpha", 400)
        self.assertIn("طبيعي", msg1)
        self.assertEqual(monitor.get_usage("agent_alpha"), 400)
        
        msg2 = monitor.add_usage("agent_alpha", 400)
        self.assertIn("تحذيري", msg2)
        
        msg3 = monitor.add_usage("agent_alpha", 200)
        self.assertIn("حرج", msg3)
        self.assertEqual(monitor.get_usage("agent_alpha"), 1000)

if __name__ == "__main__":
    unittest.main()
```
