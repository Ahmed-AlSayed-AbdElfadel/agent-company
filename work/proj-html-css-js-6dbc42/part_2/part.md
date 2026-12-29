هنا ملف بايثون بينشئ ملف الـ CSS المطلوب بالتنسيقات المتجاوبة والمتغيرات مع التأكد من تحقيق كل معايير القبول.

```python
import os

CSS_CONTENT = """
:root {
    --primary-color: #2c3e50;
    --secondary-color: #3498db;
    --accent-color: #e74c3c;
    --bg-color: #f8f9fa;
    --text-color: #333333;
    --font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
    --spacing: 16px;
}

* {
    box-sizing: border-box;
    margin: 0;
    padding: 0;
}

body {
    font-family: var(--font-family);
    background-color: var(--bg-color);
    color: var(--text-color);
    line-height: 1.6;
    padding: var(--spacing);
}

.container {
    max-width: 1200px;
    margin: 0 auto;
    display: flex;
    flex-direction: column;
    gap: var(--spacing);
}

.header {
    background-color: var(--primary-color);
    color: #ffffff;
    padding: calc(var(--spacing) * 1.5);
    text-align: center;
    border-radius: 8px;
}

.main-content {
    display: grid;
    grid-template-columns: 1fr;
    gap: var(--spacing);
}

.card {
    background-color: #ffffff;
    padding: var(--spacing);
    border-radius: 8px;
    box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
}

.btn {
    background-color: var(--secondary-color);
    color: #ffffff;
    padding: 10px 20px;
    border: none;
    border-radius: 4px;
    cursor: pointer;
    font-size: 1rem;
    transition: background-color 0.3s ease;
}

.btn:hover {
    background-color: var(--primary-color);
}

@media (min-width: 768px) {
    .main-content {
        grid-template-columns: repeat(3, 1fr);
    }
}
"""

def generate_css_file(filename="styles.css"):
    with open(filename, "w", encoding="utf-8") as f:
        f.write(CSS_CONTENT.strip())
    return filename

if __name__ == "__main__":
    file_name = generate_css_file()
    print(f"تم إنشاء ملف التنسيقات بنجاح: {file_name}")
```

هنا اختبارات التأكد من صحة وجودة الكاتب ومتطلبات القبول:

```python
import os

def run_tests():
    filename = "styles.css"
    if os.path.exists(filename):
        os.remove(filename)
        
    from __main__ import generate_css_file, CSS_CONTENT
    generated_file = generate_css_file(filename)
    
    assert os.path.exists(generated_file), "ملف الـ CSS لم يتم إنشاؤه"
    
    with open(generated_file, "r", encoding="utf-8") as f:
        content = f.read()
        
    assert ":root" in content, "مفقود تعريف المتغيرات (:root)"
    assert "--primary-color" in content, "مفقود متغير اللون الأساسي"
    assert "@media" in content, "مفقود دعم التجاوب للشاشات المختلفة"
    assert ".card" in content and ".btn" in content and ".header" in content, "عدد العناصر أقل من الحد المطلوب (3 عناصر)"
    
    os.remove(generated_file)
    print("تمت اجتياز جميع اختبارات الـ CSS بنجاح.")

if __name__ == "__main__":
    run_tests()
```
