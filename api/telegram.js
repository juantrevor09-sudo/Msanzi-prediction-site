// api/telegram.js - FULL FILE - Bot + Admin Approval
const BOT_TOKEN = process.env.BOT_TOKEN;
const ADMIN_ID = process.env.ADMIN_ID;
globalThis.store = globalThis.store || new Map();

export default async function handler(req, res) {
  if (req.method !== 'POST') return res.status(200).json({ ok: true });

  const update = req.body;

  // 1. ADMIN TAPS APPROVE / DECLINE IN BOT
  if (update.callback_query) {
    const data = update.callback_query.data; // approve_xxx or decline_xxx
    const id = data.replace('approve_', '').replace('decline_', '');
    const approved = data.startsWith('approve_');
    const old = globalThis.store.get(id) || {};
    globalThis.store.set(id, { ...old, status: approved ? 'approved' : 'declined' });

    await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/answerCallbackQuery`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        callback_query_id: update.callback_query.id,
        text: approved ? '✅ Approved! Client will proceed.' : '❌ Declined'
      })
    });

    // Update admin message to show result
    try {
      await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/editMessageCaption`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          chat_id: ADMIN_ID,
          message_id: update.callback_query.message.message_id,
          caption: (update.callback_query.message.caption || '') + `\n\n${approved ? '✅ APPROVED' : '❌ DECLINED'}`
        })
      });
    } catch (e) {}
    return res.json({ ok: true });
  }

  // 2. USER SENDS MESSAGE TO BOT
  if (update.message) {
    const chatId = update.message.chat.id;
    const text = update.message.text || '';

    if (text === '/start') {
      await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/sendMessage`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          chat_id: chatId,
          text: '👋 Welcome to Msanzi Predictions!\n\nPlease use our website to submit your voucher:\nhttps://msanzi-prediction-site.vercel.app\n\nWe will check it and send you approval.'
        })
      });
      return res.json({ ok: true });
    }

    // If user sends photo directly to bot (old flow) - forward to admin
    if (update.message.photo) {
      const photo = update.message.photo[update.message.photo.length - 1];
      await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/sendPhoto`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          chat_id: ADMIN_ID,
          photo: photo.file_id,
          caption: `📸 Photo from user ${chatId}\nUsername: @${update.message.from.username || 'no username'}`
        })
      });
      await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/sendMessage`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ chat_id: chatId, text: '✅ Received! Admin is checking. Please also use website for faster approval.' })
      });
      return res.json({ ok: true });
    }
  }

  return res.json({ ok: true });
}
