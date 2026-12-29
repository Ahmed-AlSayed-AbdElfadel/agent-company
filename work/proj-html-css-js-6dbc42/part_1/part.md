```python
import os

def generate_html_file():
    html_content = """<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>نظام إدارة الوكلاء</title>
    <link rel="stylesheet" href="assets/css/style.css">
</head>
<body>
    <header id="app-header" class="header-container">
        <h1>نظام الإدارة المركزي</h1>
    </header>
    
    <nav id="app-navigation" class="nav-container">
        <ul id="nav-links">
            <li><a href="/">الرئيسية</a></li>
            <li><a href="/agents">الوكلاء</a></li>
        </ul>
    </nav>
    
    <main id="app-main" class="main-container">
        <section id="data-display-area" class="data-section">
            <h2>قائمة البيانات</h2>
        </section>
        
        <section id="action-panel" class="control-section">
            <button id="submit-action">تنفيذ العملية</button>
        </section>
    </main>
    
    <footer id="app-footer" class="footer-container">
        <p>إصدار النظام 2.0.0</p>
    </footer>

    <script src="assets/js/script.js"></script>
</body>
</html>
"""
    os.makedirs("assets/css", exist_ok=True)
    os.makedirs("assets/js", exist_ok=True)
    with open("index.html", "w", encoding="utf-8") as f:
        f.write(html_content)

if __name__ == "__main__":
    generate_html_file()
```

```python
import os

def test_html_structure():
    assert os.path.exists("index.html"), "ملف index.html لم يتم إنشاؤه"
    
    with open("index.html", "r", encoding="utf-8") as f:
        content = f.read()
        
    assert 'href="assets/css/style.css"' in content, "مسار ملف الـ CSS غير صحيح"
    assert 'src="assets/js/script.js"' in content, "مسار ملف الـ JS غير صحيح"
    
    required_ids = [
        'id="app-header"',
        'id="app-navigation"',
        'id="app-main"',
        'id="data-display-area"',
        'id="action-panel"',
        'id="app-footer"'
    ]
    
    for element_id in required_ids:
        assert element_id in content, f"العنصر ذو المعرف {element_id} مفقود"

if __name__ == "__main__":
    test_html_structure()
```
