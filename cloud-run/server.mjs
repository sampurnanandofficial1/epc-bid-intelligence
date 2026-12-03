import http from 'node:http';

const PORT = Number(process.env.PORT || 8080);
const API_KEY = process.env.GEMINI_API_KEY;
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
  const current = requests.get(ip) || [];
  const recent = current.filter(t => now - t < WINDOW_MS);
  if (recent.length >= MAX_PER_WINDOW) return true;
  recent.push(now);
  requests.set(ip, recent);
  if (requests.size > 2000) {
    for (const [key, times] of requests) {
      if (!times.some(t => now - t < WINDOW_MS)) requests.delete(key);
    }
  }
  return false;
}

const server = http.createServer(async (req, res) => {
  const origin = req.headers.origin || '';
  if (req.method === 'OPTIONS') {
    if (origin !== ALLOWED_ORIGIN) return send(res, 403, { error: { message: 'Origin not allowed.' } }, ALLOWED_ORIGIN);
    res.writeHead(204, {
      'Access-Control-Allow-Origin': ALLOWED_ORIGIN,
      'Access-Control-Allow-Methods': 'POST, OPTIONS',
      'Access-Control-Allow-Headers': 'Content-Type',
      'Access-Control-Max-Age': '600',
      'Vary': 'Origin'
    });
    return res.end();
  }

  // Public health probe: contains no secret or user data and is used by curl/Cloud Run checks.
  if (req.url === '/health' && req.method === 'GET') {
    return send(res, 200, { ok: true, provider: 'Google Gemini', configured: Boolean(API_KEY) }, origin === ALLOWED_ORIGIN ? origin : ALLOWED_ORIGIN);
  }
  if (origin !== ALLOWED_ORIGIN) return send(res, 403, { error: { message: 'Origin not allowed.' } }, ALLOWED_ORIGIN);
  if (req.url !== '/v1/chat/completions' || req.method !== 'POST') {
    return send(res, 404, { error: { message: 'Not found.' } }, origin);
  }
  if (!API_KEY) return send(res, 503, { error: { message: 'Gemini service is not configured.' } }, origin);
  const ip = (req.headers['x-forwarded-for'] || '').split(',')[0].trim() || req.socket.remoteAddress || 'unknown';
  if (rateLimited(ip)) return send(res, 429, { error: { message: 'Too many requests. Wait one minute and try again.' } }, origin);

  let raw = '';
  try {
    for await (const chunk of req) {
      raw += chunk;
      if (Buffer.byteLength(raw) > MAX_BODY) {
        req.destroy();
        return send(res, 413, { error: { message: 'Request is too large.' } }, origin);
      }
    }
    const input = JSON.parse(raw || '{}');
    if (!Array.isArray(input.messages) || !input.messages.length) {
      return send(res, 400, { error: { message: 'A messages array is required.' } }, origin);
    }
    const model = String(input.model || 'gemini-3.5-flash-lite');
    if (!/^gemini-[a-zA-Z0-9.-]+$/.test(model)) {
      return send(res, 400, { error: { message: 'Only Gemini models are allowed.' } }, origin);
    }
    const response = await fetch('https://generativelanguage.googleapis.com/v1beta/openai/chat/completions', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json', 'Authorization': 'Bearer ' + API_KEY },
      body: JSON.stringify({
        model,
        messages: input.messages,
        temperature: 0,
        max_tokens: 8192,
        ...(input.response_format ? { response_format: input.response_format } : {})
      }),
      signal: AbortSignal.timeout(90_000)
    });
    const text = await response.text();
    res.writeHead(response.status, {
      'Content-Type': 'application/json; charset=utf-8',
      'Cache-Control': 'no-store',
      'Access-Control-Allow-Origin': ALLOWED_ORIGIN,
      'Vary': 'Origin',
      'X-Content-Type-Options': 'nosniff'
    });
    return res.end(text);
  } catch (error) {
    return send(res, 502, { error: { message: 'Gemini request failed: ' + (error.name === 'TimeoutError' ? 'request timed out.' : 'upstream service unavailable.') } }, origin);
  }
});

server.listen(PORT, '0.0.0.0', () => {
  console.log('Gemini proxy listening on ' + PORT);
});
