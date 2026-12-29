```python
import json

class AuthManager:
    def __init__(self, authorized_users):
        self.authorized_users = authorized_users

    def verify_user(self, username):
        if username in self.authorized_users:
            return {"status": "success", "message": "تم التصريح بالدخول"}
        return {"status": "error", "message": "مستخدم غير مصرح له"}

def generate_js_auth(authorized_users):
    users_json = json.dumps(authorized_users)
    js_code = f"""
    const authorizedUsers = {users_json};
    function checkAccess(username) {{
        if (authorizedUsers.includes(username)) {{
            console.log("تم التصريح بالدخول");
            return true;
        }} else {{
            console.error("مستخدم غير مصرح له");
            return false;
        }}
    }}
    """
    return js_code

if __name__ == "__main__":
    users = ["admin", "engineer_01", "manager"]
    auth = AuthManager(users)
    
    # اختبار التحقق
    assert auth.verify_user("admin")["status"] == "success"
    assert auth.verify_user("guest")["status"] == "error"
    
    print("تمت عملية التحقق بنجاح")
```

```python
import unittest

class TestAuthSystem(unittest.TestCase):
    def setUp(self):
        self.users = ["admin", "user1"]
        self.auth = AuthManager(self.users)

    def test_authorized_user(self):
        result = self.auth.verify_user("admin")
        self.assertEqual(result["status"], "success")

    def test_unauthorized_user(self):
        result = self.auth.verify_user("hacker")
        self.assertEqual(result["status"], "error")

if __name__ == "__main__":
    unittest.main()
```
