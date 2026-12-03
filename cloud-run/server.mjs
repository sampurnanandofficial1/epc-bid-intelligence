'use strict';
const http = require('node:http');

const PORT = Number(process.env.PORT || 8080);
const API_KEY = process.env.ANTHROPIC_API_KEY;
const ALLOWED_ORIGIN = process.env.ALLOWED_ORIGIN || 'https://sampurnanandofficial1.github.io';
const MAX_BODY = 64 * 1024;
const WINDOW_MS = 60_000;
const MAX_PER_WINDOW = 12;
const requests = new Map();

function send(res, status, body, origin) {
  res.writeHead(status, {
    'Content-Type': 'application/json; charset=utf-8',
    'Cache-Control': 'no-store',
    'Access-Control-Allow-Origin': origin || ALLOWED_ORIGIN,
    'Vary': 'Origin',
    'X-Content-Type-Options': 'nosniff'
  });
  res.end(JSON.stringify(body));
}
function rateLimited(ip) {
  const now = Date.now();
  const recent = (requests.get(ip) || []).filter(t => now - t < WINDOW_MS);
  if (recent.length >= MAX_PER_WINDOW) return true;
  recent.push(now); requests.set(ip, recent);
  if (requests.size > 2000) for (const [key, times] of requests) if (!times.some(t => now - t < WINDOW_MS)) requests.delete(key);
  return false;
}
const server = http.createServer(async (req, res) => {
  const origin = req.headers.origin || '';
  if (req.method === 'OPTIONS') {
    if (origin !== ALLOWED_ORIGIN) return send(res, 403, {error:{message:'Origin not allowed.'}}, ALLOWED_ORIGIN);
    res.writeHead(204, {'Access-Control-Allow-Origin':ALLOWED_ORIGIN,'Access-Control-Allow-Methods':'POST, OPTIONS','Access-Control-Allow-Headers':'Content-Type','Access-Control-Max-Age':'600','Vary':'Origin'});
    return res.end();
  }
  if (origin !== ALLOWED_ORIGIN) return send(res,403,{error:{message:'Origin not allowed.'}},ALLOWED_ORIGIN);
  if (req.url === '/health' && req.method === 'GET') return send(res,200,{ok:true,provider:'Anthropic Claude',configured:Boolean(API_KEY)},origin);
  if (req.url !== '/v1/chat/completions' || req.method !== 'POST') return send(res,404,{error:{message:'Not found.'}},origin);
  if (!API_KEY) return send(res,503,{error:{message:'Claude service is not configured.'}},origin);
  const ip=(req.headers['x-forwarded-for']||'').split(',')[0].trim()||req.socket.remoteAddress||'unknown';
  if(rateLimited(ip)) return send(res,429,{error:{message:'Too many requests. Wait one minute and try again.'}},origin);
  let raw='';
  try {
    for await (const chunk of req) {
      raw += chunk;
      if (Buffer.byteLength(raw)>MAX_BODY) {
        res.writeHead(413,{'Content-Type':'application/json; charset=utf-8','Cache-Control':'no-store','Access-Control-Allow-Origin':ALLOWED_ORIGIN,'Vary':'Origin'});
        res.end(JSON.stringify({error:{message:'Request is too large.'}}));
        req.destroy();
        return;
      }
    }
    const input=JSON.parse(raw||'{}');
    if(!Array.isArray(input.messages)||!input.messages.length) return send(res,400,{error:{message:'A messages array is required.'}},origin);
    const model=String(input.model||'claude-sonnet-4-6');
    if(!/^claude-[a-zA-Z0-9.-]+$/.test(model)) return send(res,400,{error:{message:'Only Claude models are allowed.'}},origin);
    const system=input.messages.filter(m=>m.role==='system').map(m=>String(m.content||'')).join('\n\n');
    const messages=input.messages.filter(m=>m.role==='user'||m.role==='assistant').map(m=>({role:m.role,content:String(m.content||'')}));
    if(!messages.length) return send(res,400,{error:{message:'At least one user or assistant message is required.'}},origin);
    const response=await fetch('https://api.anthropic.com/v1/messages',{
      method:'POST',
      headers:{'Content-Type':'application/json','x-api-key':API_KEY,'anthropic-version':'2023-06-01'},
      body:JSON.stringify({model,max_tokens:Math.min(Math.max(Number(input.max_tokens)||8192,1),8192),temperature:0,system,messages}),
      signal:AbortSignal.timeout(90_000)
    });
    const upstream=await response.json().catch(()=>({}));
    if(!response.ok) return send(res,response.status,{error:{message:upstream.error?.message||'Anthropic API request failed.'}},origin);
    const content=(upstream.content||[]).filter(x=>x.type==='text').map(x=>x.text).join('\n');
    return send(res,200,{id:upstream.id||'claude-proxy',object:'chat.completion',created:Math.floor(Date.now()/1000),model,choices:[{index:0,message:{role:'assistant',content},finish_reason:upstream.stop_reason||'end_turn'}]},origin);
  } catch(error) {
    return send(res,502,{error:{message:'Claude request failed: '+(error.name==='TimeoutError'?'request timed out.':'upstream service unavailable.')}},origin);
  }
});
server.listen(PORT,'0.0.0.0',()=>console.log('Claude proxy listening on '+PORT));
