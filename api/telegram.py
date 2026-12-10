from http.server import BaseHTTPRequestHandler
import os, json, urllib.request, urllib.parse

TOKEN = os.environ.get("BOT_TOKEN", "")
ADMIN_ID = os.environ.get("ADMIN_ID", "")
BASE = f"https://api.telegram.org/bot{TOKEN}"

def send(chat_id, text, reply_markup=None):
    data = {"chat_id": chat_id, "text": text, "parse_mode": "HTML"}
    if reply_markup:
        data["reply_markup"] = json.dumps(reply_markup)
    req = urllib.request.Request(BASE + "/sendMessage", data=urllib.parse.urlencode(data).encode(), headers={"Content-Type": "application/x-www-form-urlencoded"})
    try: urllib.request.urlopen(req, timeout=10).read()
    except Exception as e: print(e)

def send_photo(chat_id, file_id, caption, markup):
    data = {"chat_id": chat_id, "photo": file_id, "caption": caption, "reply_markup": json.dumps(markup)}
    req = urllib.request.Request(BASE + "/sendPhoto", data=urllib.parse.urlencode(data).encode(), headers={"Content-Type": "application/x-www-form-urlencoded"})
    try: urllib.request.urlopen(req, timeout=10).read()
    except Exception as e: print(e)

def answer_cb(cb_id):
    data = {"callback_query_id": cb_id, "text": "Done"}
    req = urllib.request.Request(BASE + "/answerCallbackQuery", data=urllib.parse.urlencode(data).encode(), headers={"Content-Type": "application/x-www-form-urlencoded"})
    try: urllib.request.urlopen(req, timeout=10).read()
    except: pass

class handler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(length)
        try: update = json.loads(body.decode())
        except: update = {}
        if "message" in update:
            msg = update["message"]
            chat_id = msg["chat"]["id"]
            text = msg.get("text", "")
            if text == "/start":
                send(chat_id, "👋 Welcome to <b>Msanzi Predictions</b>!\n\nSend a screenshot of your bet slip.\n\nWe will check it and send you approval.")
            elif "photo" in msg:
                file_id = msg["photo"][-1]["file_id"]
                send(ADMIN_ID, f"📸 NEW SLIP from {chat_id} (@{msg['chat'].get('username','')})")
                send_photo(ADMIN_ID, file_id, f"User: {chat_id}", {"inline_keyboard": [[{"text": "✅ APPROVE", "callback_data": f"ok:{chat_id}"}, {"text": "❌ REJECT", "callback_data": f"no:{chat_id}"}]]})
                send(chat_id, "✅ Received! We are checking your slip. You will get a reply soon.")
            else:
                send(chat_id, "Send a photo of your bet slip please 📸")
        if "callback_query" in update:
            cb = update["callback_query"]
            data = cb.get("data", "")
            answer_cb(cb["id"])
            admin_chat = cb["message"]["chat"]["id"]
            if data.startswith("ok:"):
                uid = data[3:]
                send(uid, "✅ <b>APPROVED!</b>\n\nYour slip is approved. Good luck! 🍀")
                send(admin_chat, "✅ Approved and user notified.")
            elif data.startswith("no:"):
                uid = data[3:]
                send(uid, "❌ Sorry, not approved. Please send a clear screenshot.")
                send(admin_chat, "❌ Rejected.")
        self.send_response(200)
        self.send_header('Content-Type', 'application/json')
        self.end_headers()
        self.wfile.write(b'{"ok":true}')
        return
    def do_GET(self):
        self.send_response(200)
        self.end_headers()
        self.wfile.write(b'Bot is alive')
        return
