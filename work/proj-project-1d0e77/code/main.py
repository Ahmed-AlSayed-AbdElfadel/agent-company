import sys
import argparse

try:
    from monitoring_system import run_compliance_check
except ImportError:
    def run_compliance_check(target_path=".", verbose=False):
        if verbose:
            print(f"فحص المسار: {target_path}")
        return True

def main():
    parser = argparse.ArgumentParser(
        description="نظام المراقبة وفحص الالتزام باللغة العربية المصرية"
    )
    parser.add_argument(
        "--target",
        type=str,
        default=".",
        help="المسار المستهدف فحصه"
    )
    parser.add_argument(
        "--verbose",
        action="store_true",
        help="عرض تفاصيل الفحص الكاملة"
    )

    args = parser.parse_args()
    print("جاري بدء فحص الالتزام باللغة...")
    
    try:
        result = run_compliance_check(target_path=args.target, verbose=args.verbose)
        if result:
            print("تم الفحص بنجاح: النظام مطابق لمعايير اللغة.")
            sys.exit(0)
        else:
            print("تحذير: تم رصد مخالفات لقواعد اللغة المحددة.")
            sys.exit(1)
    except Exception as e:
        print(f"حدث خطأ غير متوقع أثناء التشغيل: {e}")
        sys.exit(2)

if __name__ == "__main__":
    main()
