```python
import sys
from processing import process_suppliers
from declaration import declare_results

def main():
    print("بدء تشغيل أداة تصميم واجهات وتوليد بوستات الموردين...")
    try:
        data = process_suppliers()
        declare_results(data)
        print("تم الانتهاء بنجاح وتوليد المخرجات المطلوبة.")
    except Exception as e:
        print(f"حدث خطأ أثناء التشغيل: {e}")
        sys.exit(1)

if __name__ == "__main__":
    main()
```

```python
import unittest
from unittest.mock import patch
import main

class TestMainCLI(unittest.TestCase):
    @patch('main.process_suppliers')
    @patch('main.declare_results')
    def test_main_calls_modules(self, mock_declare, mock_process):
        mock_process.return_value = [{"id": 1, "name": "مورد اختبار"}]
        main.main()
        mock_process.assert_called_once()
        mock_declare.assert_called_once_with([{"id": 1, "name": "مورد اختبار"}])

if __name__ == "__main__":
    unittest.main()
```
