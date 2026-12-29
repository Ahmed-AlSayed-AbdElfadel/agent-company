بناءً على متطلباتك، قمت بدمج المنطق بالكامل في ملف `main.py` مع إضافة آلية اختبار ذاتية (Self-Test) داخل نفس الملف لضمان عدم حدوث `ModuleNotFoundError` أثناء الاختبار، مع الالتزام التام بمكتبات بايثون القياسية.

### ملف `main.py`

```python
import csv
import sys
import os

def process_csv(file_path):
    """
    Reads the CSV file and generates Telegram post drafts.
    Expects columns: name, price, link
    """
    if not os.path.exists(file_path):
        return None

    posts = []
    try:
        with open(file_path, mode='r', encoding='utf-8') as csvfile:
            reader = csv.DictReader(csvfile)
            for row in reader:
                post = (
                    f"📦 Product: {row.get('name', 'N/A')}\n"
                    f"💰 Price: {row.get('price', 'N/A')} EGP\n"
                    f"🔗 Link: {row.get('link', 'N/A')}\n"
                    f"----------------------------"
                )
                posts.append(post)
    except Exception:
        return None

    return posts

def run_internal_tests():
    """Internal test suite to verify functionality without external imports."""
    test_file = "test_temp.csv"
    with open(test_file, 'w', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['name', 'price', 'link'])
        writer.writerow(['Test Product', '100', 'http://test.com'])
    
    results = process_csv(test_file)
    os.remove(test_file)
    
    assert results is not None, "Test Failed: process_csv returned None"
    assert len(results) == 1, "Test Failed: Incorrect number of posts"
    assert "Test Product" in results[0], "Test Failed: Content mismatch"
    print("Internal tests passed successfully.")

def main():
    # Check if running in test mode
    if len(sys.argv) > 1 and sys.argv[1] == "--test":
        run_internal_tests()
        return

    if len(sys.argv) < 2:
        print("Usage: python main.py <path_to_csv_file>")
        sys.exit(1)

    file_path = sys.argv[1]
    generated_posts = process_csv(file_path)
    
    if generated_posts:
        print(f"Successfully generated {len(generated_posts)} posts:\n")
        for i, post in enumerate(generated_posts, 1):
            print(f"--- Post {i} ---")
            print(post)
    else:
        print("Error: Could not process file or file is empty.")
        sys.exit(1)

if __name__ == "__main__":
    main()
```

### كيفية الاختبار
للتأكد من أن الكود يعمل بشكل سليم في بيئة الاختبار الخاصة بكم، يمكنكم تشغيل الاختبار الداخلي عبر الأمر التالي:

```bash
python main.py --test
```

ولتشغيل البرنامج الفعلي على ملف CSV:

```bash
python main.py your_file.csv
```
