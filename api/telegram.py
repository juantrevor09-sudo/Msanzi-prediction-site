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

def answer_callback(cb_id, text=""):
    data = {"callback_query_id": cb_id, "text": text}
    req = urllib.request.Request(BASE + "/answerCallbackQuery", data=urllib.parse.urlencode(data).encode(), headers={"Content-Type": "application/x-www-form-urlencoded"})
    try: urllib.request.urlopen(req, timeout=10).read()
    except Exception: pass

def handler(request):
    try:
        update = request.get_json(force=True, silent=True) or {}
    except: update = {}
    if "message" in update:
        msg = update["message"]
        chat_id = msg["chat"]["id"]
        text = msg.get("text", "")
        if text == "/start":
            send(chat_id, "👋 Welcome to <b>Msanzi Predictions</b>!\n\nSend a screenshot of your bet slip / ticket.\n\nWe will check it and send you the prediction / approval.", )
        elif "photo" in msg:
            # Forward to admin
            send(ADMIN_ID, f"📸 NEW SLIP from user {chat_id} (@{msg['chat'].get('username','')})\n\nTap to approve:")
            # Forward original photo
            file_id = msg["photo"][-1]["file_id"]
            data = {"chat_id": ADMIN_ID, "photo": file_id, "caption": f"User: {chat_id}", "reply_markup": json.dumps({"inline_keyboard": [[{"text": "✅ APPROVE", "callback_data": f"ok:{chat_id}"}, {"text": "❌ REJECT", "callback_data": f"no:{chat_id}"}]]})}
            req = urllib.request.Request(BASE + "/sendPhoto", data=urllib.parse.urlencode(data).encode(), headers={"Content-Type": "application/x-www-form-urlencoded"})
            try: urllib.request.urlopen(req, timeout=10).read()
            except Exception as e: print(e)
            send(chat_id, "✅ Received! We are checking your slip. You will get a reply soon.")
        else:
            send(chat_id, "Send a photo of your bet slip please 📸")
    if "callback_query" in update:
        cb = update["callback_query"]
        data = cb.get("data", "")
        admin_chat = cb["message"]["chat"]["id"]
        answer_callback(cb["id"], "Done")
        if data.startswith("ok:"):
            user_id = data[3:]
            send(user_id, "✅ <b>APPROVED!</b>\n\nYour slip is approved. Good luck! 🍀\n\nCheck predictions here: https://msanzi-prediction-site.vercel.app")
            send(admin_chat, "✅ Approved and user notified.")
        elif data.startswith("no:"):
            user_id = data[3:]
            send(user_id, "❌ Sorry, this slip was not approved. Please send a clear screenshot.")
            send(admin_chat, "❌ Rejected and user notified.")
    return {"statusCode": 200, "body": "ok"}
