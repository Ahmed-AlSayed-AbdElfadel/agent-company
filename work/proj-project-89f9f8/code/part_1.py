import json
import urllib.parse
import urllib.request
import sys


def send_telegram_message(token, chat_id, message):
    if not token or not chat_id:
        return {"ok": False, "description": "Token or Chat ID missing."}

    url = f"https://api.telegram.org/bot{token}/sendMessage"
    payload = {"chat_id": chat_id, "text": message, "parse_mode": "Markdown"}

    data = urllib.parse.urlencode(payload).encode("utf-8")
    req = urllib.request.Request(url, data=data, method="POST")

    try:
        with urllib.request.urlopen(req, timeout=10) as response:
            result = json.loads(response.read().decode("utf-8"))
            return result
    except Exception as e:
        return {"ok": False, "description": str(e)}


if __name__ == "__main__":
    if len(sys.argv) >= 4:
        bot_token = sys.argv[1]
        chat_id = sys.argv[2]
        msg = sys.argv[3]
        res = send_telegram_message(bot_token, chat_id, msg)
        print("نتيجة الإرسال:", res)
    else:
        print("الاستخدام: python main.py <BOT_TOKEN> <CHAT_ID> <MESSAGE>")
