if (update.callback_query) {
  const data = update.callback_query.data; // approve_xxx or decline_xxx
  const id = data.replace('approve_','').replace('decline_','');
  const approved = data.startsWith('approve_');
  if (globalThis.store) globalThis.store.set(id, {...globalThis.store.get(id), status: approved ? 'approved' : 'declined'});
  
  await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/answerCallbackQuery`, {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({callback_query_id: update.callback_query.id, text: approved ? '✅ Approved!' : '❌ Declined'})
  });
  await fetch(`https://api.telegram.org/bot${BOT_TOKEN}/editMessageCaption`, {
    method:'POST', headers:{'Content-Type':'application/json'},
    body: JSON.stringify({chat_id: ADMIN_ID, message_id: update.callback_query.message.message_id, caption: update.callback_query.message.caption + `\n\n${approved ? '✅ APPROVED' : '❌ DECLINED'}`})
  });
  return res.json({ok:true});
}
