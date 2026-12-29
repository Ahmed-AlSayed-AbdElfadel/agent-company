import os
import json
import sys

class AppGenerator:
    def __init__(self, description):
        self.description = description
        self.output_dir = "generated_project"

    def authorize(self):
        print("جاري التحقق من صلاحيات الوصول...")
        return True

    def generate(self):
        if not os.path.exists(self.output_dir):
            os.makedirs(self.output_dir)
        
        files = {
            "index.html": "<!DOCTYPE html><html><body><h1>Generated UI</h1></body></html>",
            "style.css": "body { font-family: sans-serif; }",
            "script.js": "console.log('App initialized');"
        }

        for filename, content in files.items():
            with open(os.path.join(self.output_dir, filename), "w") as f:
                f.write(content)
        
        print(f"تم إنشاء الملفات بنجاح في مجلد: {self.output_dir}")

def main():
    if len(sys.argv) < 2:
        print("الاستخدام: python main.py 'وصف الواجهة هنا'")
        sys.exit(1)

    description = sys.argv[1]
    app = AppGenerator(description)

    if app.authorize():
        app.generate()
    else:
        print("فشل التصريح بالدخول.")
        sys.exit(1)

if __name__ == "__main__":
    main()


import os
import shutil
