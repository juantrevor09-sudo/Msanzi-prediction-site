export default async function handler(req, res) {
  const TOKEN = process.env.BOT_TOKEN;
  const ADMIN_ID = process.env.ADMIN_ID;
  const BASE = `https://api.telegram.org/bot${TOKEN}`;

  async function send(chat_id, text, markup) {
    const body = { chat_id, text, parse_mode: "HTML" };
    if (markup) body.reply_markup = markup;
    await fetch(`${BASE}/sendMessage`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
  }
  async function sendPhoto(chat_id, photo, caption, markup) {
    await fetch(`${BASE}/sendPhoto`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ chat_id, photo, caption, reply_markup: markup }) });
  }

  if (req.method === "GET") return res.status(200).send("Bot is alive");

  const update = req.body || {};
  try {
    if (update.message) {
      const msg = update.message;
      const chat_id = msg.chat.id;
      const text = msg.text || "";
      if (text === "/start") {
        await send(chat_id, "👋 Welcome to <b>Msanzi Predictions</b>!\n\nSend a screenshot of your bet slip.\n\nWe will check it and send you approval.");
      } else if (msg.photo) {
        const file_id = msg.photo[msg.photo.length - 1].file_id;
        await send(ADMIN_ID, `📸 NEW SLIP from ${chat_id} (@${msg.chat.username || ""})`);
        await sendPhoto(ADMIN_ID, file_id, `User: ${chat_id}`, { inline_keyboard: [[{ text: "✅ APPROVE", callback_data: `ok:${chat_id}` }, { text: "❌ REJECT", callback_data: `no:${chat_id}` }]] });
        await send(chat_id, "✅ Received! We are checking your slip. You will get a reply soon.");
      } else {
        await send(chat_id, "Send a photo of your bet slip please 📸");
      }
    }
    if (update.callback_query) {
      const cb = update.callback_query;
      const data = cb.data || "";
      const admin_chat = cb.message.chat.id;
      await fetch(`${BASE}/answerCallbackQuery`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ callback_query_id: cb.id, text: "Done" }) });
      if (data.startsWith("ok:")) {
        const uid = data.slice(3);
        await send(uid, "✅ <b>APPROVED!</b>\n\nYour slip is approved. Good luck! 🍀");
        await send(admin_chat, "✅ Approved and user notified.");
      } else if (data.startsWith("no:")) {
        const uid = data.slice(3);
        await send(uid, "❌ Sorry, not approved. Please send a clear screenshot.");
        await send(admin_chat, "❌ Rejected.");
      }
    }
  } catch (e) { console.log(e); }
  return res.status(200).json({ ok: true });
}
