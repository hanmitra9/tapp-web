// tapp-relay — opens TikTok pages from an Indonesian server for the submission-check bot.
// TikTok hides some videos from foreign IPs (statusCode 10231 cross_border_violation); from Jakarta they load normally.
//   GET /            → health ({ ok, secret: true|false })
//   GET /tiktok?url= → the TikTok page HTML, with the upstream status in x-upstream-status.
//                      Needs header x-relay-secret = RELAY_SECRET. Only TikTok hosts are fetched (no open proxy).
// No dependencies: Node 20+. Env: RELAY_SECRET (required), PORT (default 8080).
import { createServer } from 'node:http';
import { timingSafeEqual } from 'node:crypto';

const SECRET = process.env.RELAY_SECRET ?? '';
const PORT = Number(process.env.PORT ?? 8080);
const HOSTS = new Set(['www.tiktok.com', 'tiktok.com', 'm.tiktok.com', 'vm.tiktok.com', 'vt.tiktok.com']);
const UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36';

const send = (res, status, body, headers = {}) => {
  res.writeHead(status, { 'Content-Type': 'application/json', 'Cache-Control': 'no-store', ...headers });
  res.end(typeof body === 'string' ? body : JSON.stringify(body));
};
const authorized = (given) => {
  if (!SECRET || typeof given !== 'string') return false;
  const a = Buffer.from(given), b = Buffer.from(SECRET);
  return a.length === b.length && timingSafeEqual(a, b);
};
const tiktokUrl = (raw) => {
  try {
    const u = new URL(raw);
    return u.protocol === 'https:' && HOSTS.has(u.hostname) ? u : null;
  } catch { return null; }
};

createServer(async (req, res) => {
  const url = new URL(req.url ?? '/', 'http://relay');
  if (req.method !== 'GET') return send(res, 405, { error: 'method_not_allowed' });
  if (url.pathname === '/') return send(res, 200, { ok: true, secret: !!SECRET });
  if (url.pathname !== '/tiktok') return send(res, 404, { error: 'not_found' });
  if (!authorized(req.headers['x-relay-secret'])) return send(res, 401, { error: 'unauthorized' });
  const target = tiktokUrl(url.searchParams.get('url') ?? '');
  if (!target) return send(res, 400, { error: 'tiktok_url_required' });
  try {
    const r = await fetch(target, { headers: { 'User-Agent': UA, 'Accept-Language': 'id-ID,id;q=0.9,en;q=0.8' }, redirect: 'follow',
      signal: AbortSignal.timeout(15_000) });
    // Only follow redirects that stay on TikTok.
    if (!HOSTS.has(new URL(r.url).hostname)) return send(res, 502, { error: 'redirected_off_tiktok' });
    const html = await r.text();
    send(res, 200, html, { 'Content-Type': 'text/html; charset=utf-8', 'x-upstream-status': String(r.status) });
  } catch (e) {
    send(res, 502, { error: 'fetch_failed', detail: String(e?.message ?? e).slice(0, 200) });
  }
}).listen(PORT, () => console.log(`tapp-relay on :${PORT}${SECRET ? '' : ' (RELAY_SECRET missing: /tiktok refuses every request)'}`));
