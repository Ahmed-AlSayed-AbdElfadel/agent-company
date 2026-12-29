import csv
import json

class TelegramBotManager:
    def __init__(self):
        self.products = []
        self.current_index = 0

    def load_csv(self, file_path):
        try:
            with open(file_path, mode='r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                self.products = [{"data": row, "post_text": f"منتج: {row.get('name', 'N/A')}\nسعر: {row.get('price', '0')}", "status": "pending"} for row in reader]
            return True
        except Exception:
            return False

    def get_current_product(self):
        if 0 <= self.current_index < len(self.products):
            return self.products[self.current_index]
        return None

    def update_post_text(self, new_text):
        if 0 <= self.current_index < len(self.products):
            self.products[self.current_index]["post_text"] = new_text

    def set_status(self, status):
        if 0 <= self.current_index < len(self.products):
            self.products[self.current_index]["status"] = status

    def next_product(self):
        if self.current_index < len(self.products) - 1:
            self.current_index += 1
            return True
        return False

    def prev_product(self):
        if self.current_index > 0:
            self.current_index -= 1
            return True
        return False
