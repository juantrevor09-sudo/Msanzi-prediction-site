// api/submit.js
const BOT_TOKEN = process.env.BOT_TOKEN;
const ADMIN_ID = process.env.ADMIN_ID;
// Simple in-memory store (for production use Upstash Redis - I'll show you after)
globalThis.store = globalThis.store || new Map();

export default async function handler(req, res) {
  if (req.method !== 'POST') return res.status(405).json({error:'POST only'});
  const { id, step, site, pkg, pin, username, photo } = req.body; // photo = base64
  // Save as pending
  globalThis.store.set(id, { step, status: 'pending', pin, username, site, pkg });
  
  // Send to Admin in Telegram
  const caption = `🔔 NEW VOUCHER ${step}\n\nSite: ${site}\nPackage: ${pkg}\nPIN: ${pin}\nUser: ${username}\nID: ${id}`;
  // Send photo if present
  if (photo) {
    const buf = Buffer.from(photo.split(',')[1], 'base64');
    const form = new FormData();
    form.append('chat_id', ADMIN_ID);
    form.append('caption', caption);
    form.append('photo', new Blob([buf], {type:'image/jpeg'}), 'voucher.jpg');
    form.append('reply_markup', JSON.stringify({
      inline_keyboard: [[
        {text:'✅ Allow Proceed', callback_data:`approve_${id}`},
        {text:'❌ Decline', callback_data:`decline_${id}`}
      ]]
    }));
    await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/sendPhoto`, {method:'POST', body: form});
  } else {
    await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/sendMessage`, {
      method:'POST', headers:{'Content-Type':'application/json'},
      body: JSON.stringify({chat_id: ADMIN_ID, text: caption, reply_markup:{inline_keyboard:[[{text:'✅ Allow Proceed', callback_data:`approve_${id}`},{text:'❌ Decline', callback_data:`decline_${id}` }]]}})
    });
  }
  return res.json({ok:true, id});
}
