إليك محرك توليد الكود (Code Generator Engine) الذي يقوم بإنشاء هيكل الواجهة البرمجية بناءً على المدخلات، مع الالتزام بمعايير الوصول (Accessibility) وهيكلة الملفات المنفصلة.

```python
import os

def generate_web_interface(project_name, title, content_description):
    if not os.path.exists(project_name):
        os.makedirs(project_name)

    html_content = f"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{title}</title>
    <link rel="stylesheet" href="style.css">
</head>
<body>
    <header>
        <h1>{title}</h1>
    </header>
    <main>
        <section id="content">
            <p>{content_description}</p>
        </section>
    </main>
    <script src="script.js"></script>
</body>
</html>"""

    css_content = """body { font-family: sans-serif; line-height: 1.6; margin: 0; padding: 20px; }
header { border-bottom: 2px solid #333; margin-bottom: 20px; }
main { padding: 10px; }"""

    js_content = "console.log('Interface initialized successfully');"

    with open(os.path.join(project_name, "index.html"), "w", encoding="utf-8") as f:
        f.write(html_content)
    with open(os.path.join(project_name, "style.css"), "w", encoding="utf-8") as f:
        f.write(css_content)
    with open(os.path.join(project_name, "script.js"), "w", encoding="utf-8") as f:
        f.write(js_content)

if __name__ == "__main__":
    generate_web_interface("my_app", "لوحة التحكم", "مرحبًا بك في واجهة المستخدم الجديدة.")
```

اختبارات التحقق من صحة المخرجات:

```python
import os

def test_generator():
    project = "test_project"
    generate_web_interface(project, "Test", "Content")
    
    assert os.path.exists(os.path.join(project, "index.html"))
    assert os.path.exists(os.path.join(project, "style.css"))
    assert os.path.exists(os.path.join(project, "script.js"))
    
    with open(os.path.join(project, "index.html"), "r", encoding="utf-8") as f:
        content = f.read()
        assert "<html lang=\"ar\"" in content
        assert "style.css" in content
        
    print("الاختبارات تمت بنجاح.")

if __name__ == "__main__":
    test_generator()
```
