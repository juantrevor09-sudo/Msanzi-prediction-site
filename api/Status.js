// api/status.js
globalThis.store = globalThis.store || new Map();
export default async function handler(req, res){
  const { id } = req.query;
  const data = globalThis.store.get(id);
  if(!data) return res.json({status:'not_found'});
  return res.json({status: data.status});
}
