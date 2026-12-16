// tapp-relay — opens TikTok pages from an Indonesian server for the submission-check bot.
// TikTok hides some videos from foreign IPs (statusCode 10231 cross_border_violation); from Jakarta they load normally.
//   GET /            → health ({ ok: true })
//   GET /tiktok?url= → the TikTok page as text, upstream status in x-upstream-status.
//                      Needs header x-relay-secret = RELAY_SECRET (32+ chars). Only TikTok hosts are fetched.
// No dependencies: Node 20+. Env: RELAY_SECRET (required, 32+ chars), PORT (default 8080), RATE_PER_MIN (default 60).
//
// Hardening: constant-time secret check; TikTok-only https URLs (no port, no credentials); every redirect hop is
// checked before it is requested (no SSRF through a redirect); 3 MB response cap; global + per-IP rate limit;
// short timeouts on both sides; response served as plain text with nosniff + a sandboxing CSP; no request logging.
import { createServer } from 'node:http';
import { timingSafeEqual, createHash } from 'node:crypto';

const SECRET = process.env.RELAY_SECRET ?? '';
const PORT = Number(process.env.PORT ?? 8080);
const RATE_PER_MIN = Math.max(1, Number(process.env.RATE_PER_MIN ?? 60));
const MAX_BYTES = 3 * 1024 * 1024;
const MAX_REDIRECTS = 3;
const HOSTS = new Set(['www.tiktok.com', 'tiktok.com', 'm.tiktok.com', 'vm.tiktok.com', 'vt.tiktok.com']);
const UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36';
const SECRET_OK = SECRET.length >= 32;
const SECRET_HASH = createHash('sha256').update(SECRET).digest();

const BASE_HEADERS = { 'Cache-Control': 'no-store', 'X-Content-Type-Options': 'nosniff',
  'Content-Security-Policy': "default-src 'none'; sandbox", 'Referrer-Policy': 'no-referrer' };
const send = (res, status, body, headers = {}) => {
  res.writeHead(status, { 'Content-Type': 'application/json', ...BASE_HEADERS, ...headers });
  res.end(typeof body === 'string' ? body : JSON.stringify(body));
};

// Compare hashes so length differences don't leak through timing either.
const authorized = (given) => SECRET_OK && typeof given === 'string'
  && timingSafeEqual(createHash('sha256').update(given).digest(), SECRET_HASH);

const tiktokUrl = (raw, base) => {
  try {
    const u = new URL(raw, base);
    return u.protocol === 'https:' && HOSTS.has(u.hostname) && !u.port && !u.username && !u.password ? u : null;
  } catch { return null; }
};

// Fixed one-minute windows: a global cap, and a per-IP cap so one caller can't use it all.
let windowStart = 0, total = 0;
const perIp = new Map();
function allow(ip) {
  const now = Date.now();
  if (now - windowStart >= 60_000) { windowStart = now; total = 0; perIp.clear(); }
  const n = (perIp.get(ip) ?? 0) + 1;
  if (total >= RATE_PER_MIN || n > Math.ceil(RATE_PER_MIN / 2)) return false;
  total++; perIp.set(ip, n);
  return true;
}

// Follow redirects by hand so each hop is validated before it is requested.
async function fetchTikTok(start) {
  let url = start;
  for (let hop = 0; hop <= MAX_REDIRECTS; hop++) {
    const r = await fetch(url, { headers: { 'User-Agent': UA, 'Accept-Language': 'id-ID,id;q=0.9,en;q=0.8' }, redirect: 'manual',
      signal: AbortSignal.timeout(15_000) });
    if (r.status >= 300 && r.status < 400) {
      const next = tiktokUrl(r.headers.get('location') ?? '', url);
      await r.body?.cancel();
      if (!next) throw Object.assign(new Error('redirected_off_tiktok'), { code: 'redirected_off_tiktok' });
      url = next;
      continue;
    }
    // Read with a hard size cap.
    const reader = r.body?.getReader();
    const chunks = []; let size = 0;
    while (reader) {
      const { done, value } = await reader.read();
      if (done) break;
      size += value.byteLength;
      if (size > MAX_BYTES) { await reader.cancel(); throw Object.assign(new Error('too_large'), { code: 'too_large' }); }
      chunks.push(value);
    }
    return { status: r.status, body: Buffer.concat(chunks) };
  }
  throw Object.assign(new Error('too_many_redirects'), { code: 'too_many_redirects' });
}

const server = createServer(async (req, res) => {
  const url = new URL(req.url ?? '/', 'http://relay');
  if (req.method !== 'GET') return send(res, 405, { error: 'method_not_allowed' }, { Allow: 'GET' });
  if (url.pathname === '/') return send(res, 200, { ok: true });
  if (url.pathname !== '/tiktok') return send(res, 404, { error: 'not_found' });
  if (!authorized(req.headers['x-relay-secret'])) return send(res, 401, { error: 'unauthorized' });
  // Behind Cloud Run / a reverse proxy the client IP is the first x-forwarded-for entry.
  const ip = String(req.headers['x-forwarded-for'] ?? req.socket.remoteAddress ?? '').split(',')[0].trim();
  if (!allow(ip)) return send(res, 429, { error: 'rate_limited' }, { 'Retry-After': '60' });
  const target = tiktokUrl(url.searchParams.get('url') ?? '');
  if (!target) return send(res, 400, { error: 'tiktok_url_required' });
  try {
    const r = await fetchTikTok(target);
    send(res, 200, r.body, { 'Content-Type': 'text/plain; charset=utf-8', 'x-upstream-status': String(r.status) });
  } catch (e) {
    send(res, 502, { error: e?.code ?? 'fetch_failed' });
  }
});
// Drop slow or stuck clients quickly.
server.headersTimeout = 10_000;
server.requestTimeout = 30_000;
server.keepAliveTimeout = 5_000;
server.listen(PORT, () => console.log(`tapp-relay on :${PORT}${SECRET_OK ? '' : ' (RELAY_SECRET missing or shorter than 32 chars: /tiktok refuses every request)'}`));
