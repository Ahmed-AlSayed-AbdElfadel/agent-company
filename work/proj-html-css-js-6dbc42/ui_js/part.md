إليك كود بايثون الشغال لمعالجة ملفات CSV وعرض المنشورات والتحقق من صلاحيات المستخدمين، معتمدًا على مكتبات البايثون القياسية فقط.

```python
import csv
import json


def process_csv_posts(csv_file_path):
    posts = []
    try:
        with open(
            csv_file_path, mode="r", encoding="utf-8", newline=""
        ) as file:
            reader = csv.DictReader(file)
            for row in reader:
                posts.append(
                    {
                        "id": row.get("id"),
                        "title": row.get("title"),
                        "content": row.get("content"),
                    }
                )
    except FileNotFoundError:
        pass
    return json.dumps(posts, ensure_ascii=False)


def check_user_authorization(username, authorized_list):
    return username in authorized_list


if __name__ == "__main__":
    allowed_users = ["admin", "moderator", "engineer"]
    print(check_user_authorization("admin", allowed_users))
```

وإليك اختبارات التحقق من صحة الكود:

```python
import os
import unittest


class TestAndroidUIJSLogic(unittest.TestCase):

    def setUp(self):
        self.test_csv = "test_posts.csv"
        with open(self.test_csv, mode="w", encoding="utf-8", newline="") as f:
            writer = csv.writer(f)
            writer.writerow(["id", "title", "content"])
            writer.writerow(["1", "عنوان تجريبي", "محتوى تجريبي"])

    def tearDown(self):
        if os.path.exists(self.test_csv):
            os.remove(self.test_csv)

    def test_process_csv_posts(self):
        result_json = process_csv_posts(self.test_csv)
        self.assertIn("عنوان تجريبي", result_json)

    def test_check_user_authorization(self):
        authorized = ["ahmed", "mohamed"]
        self.assertTrue(check_user_authorization("ahmed", authorized))
        self.assertFalse(check_user_authorization("ali", authorized))


if __name__ == "__main__":
    unittest.main()
```
