import tkinter as tk
from tkinter import messagebox

class TokenMonitorApp:
    def __init__(self, root):
        self.root = root
        self.root.title("مراقبة استهلاك التوكنز")
        self.root.geometry("350x220")
        
        self.max_tokens = 1000
        self.current_tokens = 850
        
        self.label = tk.Label(root, text=f"استهلاك الوكلاء الحالي: {self.current_tokens} من {self.max_tokens}", font=("Arial", 12))
        self.label.pack(pady=20)
        
        self.btn = tk.Button(root, text="فحص الاستهلاك", command=self.check_tokens, font=("Arial", 11))
        self.btn.pack(pady=10)
        
    def check_tokens(self):
        ratio = self.current_tokens / self.max_tokens
        if ratio >= 0.8:
            messagebox.showwarning("تنبيه مهم!", "اصبر! التوكنز قربت تخلص يا باشا، الحق ظبط الدنيا احسن تقف.")
        else:
            messagebox.showinfo("الوضع تمام", "الدنيا في السليم والتوكنز مكفية وزي الفل.")

if __name__ == "__main__":
    root = tk.Tk()
    app = TokenMonitorApp(root)
    root.mainloop()
