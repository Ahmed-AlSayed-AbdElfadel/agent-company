import sys
import os

def export_and_print():
    print("بدء عملية التصدير والطباعة...")
    
    # محاكاة لعملية التصدير والتحقق من البيئة
    output_dir = "output"
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
        
    target_file = os.path.join(output_dir, "print_job.txt")
    
    with open(target_file, "w", encoding="utf-8") as f:
        f.write("محتوى التسليم الجاهز للطباعة - تم التصدير بنجاح.")
        
    print(f"تم إنشاء الملف بنجاح في: {target_file}")
    print("اكتملت عملية التصدير والطباعة.")
    return True

if __name__ == "__main__":
    success = export_and_print()
    if success:
        sys.exit(0)
    else:
        sys.exit(1)
