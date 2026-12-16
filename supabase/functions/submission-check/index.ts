// submission-check — open a submitted post right after the creator submits and record what is publicly visible:
// the post exists, it was posted by the creator's linked account, and its counters (views/likes/comments/shares).
//   POST { submission_id } with the session JWT of that submission's creator (or an admin).
//   POST { sweep: true } with x-dispatch-secret (cron every 20 min): re-checks open clips every 6 hours for 30 days.
//   → { status: 'ok' | 'not_owner' | 'not_found' | 'unreadable', views, author, … } and a row in submission_checks.
// Nothing is approved or rejected here: the admin sees the result in review and decides.
import { createClient } from 'npm:@supabase/supabase-js@2';

const cors = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, apikey, content-type, x-client-info',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
};
const json = (status: number, body: unknown) => new Response(JSON.stringify(body), { status, headers: { ...cors, 'Content-Type': 'application/json' } });
const UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36';

type Result = { status: 'ok' | 'not_owner' | 'not_found' | 'unreadable'; author?: string | null; views?: number | null; likes?: number | null; comments?: number | null; shares?: number | null; note?: string;
  posted_at?: string | null;   // when the platform says the post was published (0072: checked against the join time)
  thumb?: string | null;      // 0091: the post's cover image (platform CDN URL), copied once into clip-thumbs
  details?: Details };         // 0100: everything else the page shows that helps review
type Details = { caption?: string | null; hashtags?: string[]; mentions?: string[]; duration_s?: number | null; saves?: number | null; music?: string | null;
  music_original?: boolean | null; author_name?: string | null; author_followers?: number | null; author_videos?: number | null;
  author_likes?: number | null; author_verified?: boolean | null; region?: string | null; is_ad?: boolean | null;
  title?: string | null; subscribers?: string | null;
  source?: 'relay' | 'tikwm' };   // where a TikTok reading came from when the direct read was blocked
// JSON string literal body → text ("\u0026" etc.).
const unq = (x?: string | null) => { if (x == null) return null; try { return JSON.parse(`"${x}"`) as string; } catch { return x; } };
const str = (src: string, key: string) => unq(src.match(new RegExp(`"${key}"\\s*:\\s*"((?:[^"\\\\]|\\\\.)*)"`))?.[1]);
const bool = (src: string, key: string) => { const m = src.match(new RegExp(`"${key}"\\s*:\\s*(true|false)`)); return m ? m[1] === 'true' : null; };
const tags = (...t: (string | null | undefined)[]) => [...new Set(t.join(' ').match(/#[\p{L}\p{N}_]+/gu) ?? [])].map((x) => x.slice(1).toLowerCase()).slice(0, 30);
// Drop empty keys so the stored object stays small.
const clean = (d: Details): Details => Object.fromEntries(Object.entries(d).filter(([, v]) => v != null && !(Array.isArray(v) && !v.length))) as Details;
// A counter from an outside source: a whole, non-negative, sane number, else null.
const count = (v: unknown) => (typeof v === 'number' && Number.isInteger(v) && v >= 0 && v < 1e12 ? v : null);
// Unix seconds → ISO, ignoring values that can't be a real post time.
const fromUnix = (n: number | null | undefined) => (n && n > 1.2e9 && n < 4e9 ? new Date(n * 1000).toISOString() : null);

const MAX_PAGE = 3_000_000;   // characters; bigger pages are not a real post page
async function page(url: string) {
  try {
    const r = await fetch(url, { headers: { 'User-Agent': UA, 'Accept-Language': 'id,en;q=0.8' }, redirect: 'follow', signal: AbortSignal.timeout(12_000) });
    if (r.status === 404) return { notFound: true as const };
    if (!r.ok) return null;
    const html = await r.text();
    return html.length <= MAX_PAGE ? { html } : null;
  } catch { return null; }
}
const num = (src: string, key: string) => { const m = src.match(new RegExp(`"${key}"\\s*:\\s*"?(\\d+)"?`)); return m ? Number(m[1]) : null; };
const same = (a?: string | null, b?: string | null) => !!a && !!b && a.replace(/^@/, '').toLowerCase() === b.replace(/^@/, '').toLowerCase();

// TikTok page through the Jakarta relay (relay/server.mjs): same HTML, but seen from an Indonesian IP.
// Off unless the function has RELAY_URL and RELAY_SECRET.
async function relayPage(url: string): Promise<string | null> {
  const base = Deno.env.get('RELAY_URL'), secret = Deno.env.get('RELAY_SECRET');
  if (!base || !secret || !/^https:\/\//.test(base)) return null;   // never send the secret over plain http
  try {
    const r = await fetch(`${base.replace(/\/$/, '')}/tiktok?url=${encodeURIComponent(url)}`,
      { headers: { 'x-relay-secret': secret }, redirect: 'error', signal: AbortSignal.timeout(20_000) });
    if (!r.ok) return null;
    const html = await r.text();
    return html.length <= MAX_PAGE ? html : null;
  } catch { return null; }
}
const NOT_FOUND_CODES = ['10204', '10216', '10222'];   // doesn't exist / private
const ttCode = (html: string) => html.match(/"statusCode":(\d+)/)?.[1];
const ttItem = (html: string) => html.match(/"itemStruct":\{"id":"(\d+)"/)?.[1];

// Defence in depth: the database already checks the link, but only https TikTok post pages are ever opened here.
const isTikTokUrl = (raw: string) => {
  try { const u = new URL(raw); return u.protocol === 'https:' && !u.port && !u.username && !u.password && /^(www\.|m\.)?tiktok\.com$/.test(u.hostname); }
  catch { return false; }
};

async function tiktok(url: string, handle: string | null): Promise<Result> {
  if (!isTikTokUrl(url)) return { status: 'unreadable', note: 'Link TikTok tidak dikenali; cek manual' };
  const p = await page(url);
  if (p && 'notFound' in p) return { status: 'not_found', note: 'Video tidak ditemukan' };
  let html = p?.html ?? '';
  let via: 'relay' | undefined;
  const code = ttCode(html);
  // Only "doesn't exist" (10204) and private (10216/10222) mean gone; other codes (e.g. 10231 cross_border_violation:
  // the video is region-limited and hidden from our server) leave the post live, so it goes to manual review instead.
  if (!ttItem(html)) {
    if (code && NOT_FOUND_CODES.includes(code)) return { status: 'not_found', note: 'Video tidak ditemukan, dihapus, atau diprivat' };
    // Hidden from our server: 1) the Jakarta relay, 2) tikwm, 3) manual review.
    const viaRelay = await relayPage(url);
    if (viaRelay && ttItem(viaRelay)) { html = viaRelay; via = 'relay'; }
    else {
      const rc = viaRelay ? ttCode(viaRelay) : undefined;
      if (rc && NOT_FOUND_CODES.includes(rc)) return { status: 'not_found', note: 'Video tidak ditemukan, dihapus, atau diprivat' };
      const alt = await tikwm(url, handle);
      if (alt) return alt;
      if (!p) return { status: 'unreadable', note: 'TikTok tidak bisa dibaca otomatis' };
      return code === '10231' ? { status: 'unreadable', note: 'Video ada, tapi dibatasi wilayah oleh TikTok sehingga bot tidak bisa membaca; cek manual' }
        : { status: 'unreadable', note: code && code !== '0' ? `TikTok menolak dibaca bot (kode ${code}); cek manual` : 'Halaman TikTok tidak berisi data video' };
    }
  }
  const author = html.match(/"author":\{[^{}]*?"uniqueId":"([^"]+)"/)?.[1] ?? null;
  const stats = html.match(/"stats"\s*:\s*\{[^{}]*"playCount"[^{}]*\}/)?.[0] ?? '';
  const at = html.slice(html.indexOf('"itemStruct"')).match(/"createTime":"?(\d{9,11})"?/)?.[1];
  const it = html.slice(html.indexOf('"itemStruct"'), html.indexOf('"itemStruct"') + 60_000);
  const authorBlock = it.match(/"author"\s*:\s*\{[^{}]*\}/)?.[0] ?? '';
  const aStats = it.match(/"authorStats"\s*:\s*\{[^{}]*\}/)?.[0] ?? '';
  const musicBlock = it.match(/"music"\s*:\s*\{[^{}]*\}/)?.[0] ?? '';
  const videoBlock = it.match(/"video"\s*:\s*\{[^{}]*?"duration"\s*:\s*\d+/)?.[0] ?? '';
  const caption = str(it, 'desc');
  // Mentions: the caption shows the tagged account's display name (e.g. @TAPP); textExtra carries the real usernames.
  const mentions = [...new Set([...it.matchAll(/"userUniqueId":"([^"]+)"/g)].map((m) => m[1]!.toLowerCase()))];
  const details = clean({ caption, hashtags: tags(caption), mentions: mentions.length ? mentions : undefined, duration_s: num(videoBlock, 'duration'), saves: num(stats, 'collectCount'),
    music: str(musicBlock, 'title'), music_original: bool(musicBlock, 'original'), author_name: str(authorBlock, 'nickname'),
    author_followers: num(aStats, 'followerCount'), author_videos: num(aStats, 'videoCount'), author_likes: num(aStats, 'heartCount'),
    author_verified: bool(authorBlock, 'verified'), region: str(it, 'locationCreated'), is_ad: bool(it, 'isAd'), source: via });
  const c = { author, views: num(stats, 'playCount'), likes: num(stats, 'diggCount'), comments: num(stats, 'commentCount'), shares: num(stats, 'shareCount'),
    posted_at: fromUnix(at ? Number(at) : null), details,
    thumb: html.slice(html.indexOf('"itemStruct"')).match(/"(?:originCover|cover)":"(https:[^"]+)"/)?.[1]?.replace(/\\u002F/g, '/') ?? null };
  if (handle && author && !same(author, handle)) return { status: 'not_owner', ...c, note: `Diposting oleh @${author}, bukan @${handle}` };
  return { status: c.views == null ? 'unreadable' : 'ok', ...c };
}

// Fallback reader (tikwm.com public API) for TikTok videos our server can't see, e.g. statusCode 10231 cross_border_violation.
type Tikwm = { code?: number; data?: { play_count?: number; digg_count?: number; comment_count?: number; share_count?: number; collect_count?: number;
  create_time?: number; duration?: number; title?: string; region?: string; is_ad?: boolean; origin_cover?: string; cover?: string;
  author?: { unique_id?: string; nickname?: string }; music_info?: { title?: string; original?: boolean } } };
async function tikwm(url: string, handle: string | null): Promise<Result | null> {
  try {
    const r = await fetch(`https://www.tikwm.com/api/?hd=0&url=${encodeURIComponent(url)}`, { headers: { 'User-Agent': UA }, redirect: 'error', signal: AbortSignal.timeout(15_000) });
    if (!r.ok) return null;
    const text = await r.text();
    if (text.length > 200_000) return null;
    const j = JSON.parse(text) as Tikwm;
    const d = j.data;
    // Third-party data: keep only well-formed values.
    if (j.code !== 0 || !d || count(d.play_count) == null) return null;
    const author = typeof d.author?.unique_id === 'string' && /^[\w.]{1,40}$/.test(d.author.unique_id) ? d.author.unique_id : null;
    const caption = typeof d.title === 'string' ? d.title.slice(0, 2200) : null;
    const mentions = [...new Set((caption?.match(/@[\w.]+/g) ?? []).map((m) => m.slice(1).toLowerCase()))];
    const txt = (v: unknown, n: number) => (typeof v === 'string' ? v.slice(0, n) : null);
    const flag = (v: unknown) => (typeof v === 'boolean' ? v : null);
    const c = { author, views: count(d.play_count), likes: count(d.digg_count), comments: count(d.comment_count), shares: count(d.share_count),
      posted_at: fromUnix(count(d.create_time)), thumb: txt(d.origin_cover, 2000) || txt(d.cover, 2000) || null,
      details: clean({ caption, hashtags: tags(caption), mentions: mentions.length ? mentions.slice(0, 20) : undefined, duration_s: count(d.duration),
        saves: count(d.collect_count), music: txt(d.music_info?.title, 200), music_original: flag(d.music_info?.original),
        author_name: txt(d.author?.nickname, 100), region: txt(d.region, 8), is_ad: flag(d.is_ad), source: 'tikwm' }) };
    if (handle && author && !same(author, handle)) return { status: 'not_owner', ...c, note: `Diposting oleh @${author}, bukan @${handle}` };
    return { status: 'ok', ...c };
  } catch { return null; }
}

function youtubeId(url: string) {
  return url.match(/(?:youtu\.be\/|[?&]v=|\/shorts\/|\/live\/|\/embed\/)([A-Za-z0-9_-]{11})/)?.[1] ?? null;
}
async function youtube(url: string, handle: string | null): Promise<Result> {
  const id = youtubeId(url);
  if (!id) return { status: 'not_found', note: 'Link YouTube tidak dikenali' };
  const p = await page(`https://www.youtube.com/watch?v=${id}`);
  if (!p) return { status: 'unreadable', note: 'YouTube tidak bisa dibaca otomatis' };
  if ('notFound' in p) return { status: 'not_found', note: 'Video tidak ditemukan' };
  const html = p.html;
  if (/"playabilityStatus":\{"status":"(ERROR|LOGIN_REQUIRED|UNPLAYABLE)"/.test(html) && !/"videoDetails"/.test(html)) return { status: 'not_found', note: 'Video tidak tersedia atau diprivat' };
  const block = html.match(/"videoDetails"\s*:\s*\{[\s\S]*?"viewCount"\s*:\s*"\d+"/)?.[0] ?? '';
  const views = num(block, 'viewCount');
  const author = html.match(/"ownerProfileUrl":"https?:\/\/www\.youtube\.com\/@([^"]+)"/)?.[1] ?? null;
  const up = html.match(/"(?:uploadDate|publishDate)":"(\d{4}-\d{2}-\d{2}[^"]*)"/)?.[1];
  const posted_at = up && !Number.isNaN(Date.parse(up)) ? new Date(up).toISOString() : null;
  const thumb = `https://i.ytimg.com/vi/${id}/hqdefault.jpg`;
  const vd = html.match(/"videoDetails"\s*:\s*\{[\s\S]{0,20000}?"isLiveContent"/)?.[0] ?? block;
  const title = str(vd, 'title'), desc = str(vd, 'shortDescription');
  const likes = Number(html.match(/"likeCount"\s*:\s*"?(\d+)"?/)?.[1] ?? NaN);
  const details = clean({ title, caption: desc ? desc.slice(0, 1500) : null, hashtags: tags(title, desc), duration_s: num(vd, 'lengthSeconds'),
    author_name: str(vd, 'author'), subscribers: html.match(/"subscriberCountText"\s*:\s*\{[\s\S]{0,400}?"simpleText"\s*:\s*"([^"]+)"/)?.[1] ?? null });
  const l = Number.isFinite(likes) ? likes : null;
  if (views == null) return { status: 'unreadable', author, thumb, details, note: 'Views YouTube tidak terbaca' };
  if (handle && author && !same(author, handle)) return { status: 'not_owner', author, views, likes: l, posted_at, thumb, details, note: `Diposting oleh @${author}, bukan @${handle}` };
  return { status: 'ok', author, views, likes: l, comments: null, shares: null, posted_at, thumb, details };
}

async function instagram(url: string, handle: string | null): Promise<Result> {
  const code = url.match(/instagram\.com\/(?:[^/]+\/)?(?:p|reel|reels|tv)\/([A-Za-z0-9_-]+)/)?.[1];
  if (!code) return { status: 'not_found', note: 'Link Instagram tidak dikenali' };
  if (!handle) return { status: 'unreadable', note: 'Akun Instagram belum terhubung' };
  try {
    const r = await fetch(`https://www.instagram.com/api/v1/users/web_profile_info/?username=${encodeURIComponent(handle)}`,
      { headers: { 'User-Agent': UA, 'x-ig-app-id': '936619743392459', 'Accept-Language': 'id,en;q=0.8' }, signal: AbortSignal.timeout(12_000) });
    if (!r.ok) return { status: 'unreadable', note: 'Instagram tidak bisa dibaca otomatis' };
    const u = (await r.json())?.data?.user;
    const edges = [...(u?.edge_owner_to_timeline_media?.edges ?? []), ...(u?.edge_felix_video_timeline?.edges ?? [])];
    // deno-lint-ignore no-explicit-any
    const n = edges.map((e: { node: Record<string, any> }) => e.node).find((x: Record<string, any>) => x?.shortcode === code);
    if (!n) return { status: 'unreadable', note: `Postingan tidak ada di 12 postingan terbaru @${handle}; dicek manual` };
    const v = n.video_view_count ?? n.video_play_count ?? null;
    return { status: 'ok', author: handle, views: typeof v === 'number' ? v : null, likes: n.edge_liked_by?.count ?? n.edge_media_preview_like?.count ?? null, comments: n.edge_media_to_comment?.count ?? null, shares: null,
      posted_at: fromUnix(typeof n.taken_at_timestamp === 'number' ? n.taken_at_timestamp : null),
      details: (() => { const cap = (n.edge_media_to_caption?.edges?.[0]?.node?.text as string | undefined) ?? null;
        return clean({ caption: cap, hashtags: tags(cap), duration_s: typeof n.video_duration === 'number' ? Math.round(n.video_duration) : null,
          author_name: u?.full_name ?? null, author_followers: u?.edge_followed_by?.count ?? null, author_videos: u?.edge_owner_to_timeline_media?.count ?? null,
          author_verified: typeof u?.is_verified === 'boolean' ? u.is_verified : null }); })(),
      thumb: (n.thumbnail_resources as { src: string; config_width: number }[] | undefined)?.find((t) => t.config_width >= 480)?.src ?? n.thumbnail_src ?? n.display_url ?? null };
  } catch { return { status: 'unreadable', note: 'Instagram tidak bisa dibaca otomatis' }; }
}

// deno-lint-ignore no-explicit-any
type Sb = any;
type Sub = { id: string; creator_id: string; platform: string; post_url: string; thumb_url?: string | null };

// TikTok's cover URL in the page can be missing; oEmbed has one too.
async function ttOembedThumb(url: string) {
  try {
    const r = await fetch(`https://www.tiktok.com/oembed?url=${encodeURIComponent(url)}`, { headers: { 'User-Agent': UA }, signal: AbortSignal.timeout(10_000) });
    return r.ok ? ((await r.json())?.thumbnail_url as string | undefined) ?? null : null;
  } catch { return null; }
}
// Platform CDN links expire: keep our own copy (public bucket clip-thumbs) and put its URL on the submission.
// Only image CDNs of the platforms we read: a cover URL comes from page data (or tikwm) and must not
// make the function fetch anything else (SSRF).
const THUMB_HOSTS = /(^|\.)(tiktokcdn(-[a-z]+)?\.com|ibyteimg\.com|byteimg\.com|ytimg\.com|cdninstagram\.com|fbcdn\.net)$/;
const thumbOk = (src: string) => { try { const u = new URL(src); return u.protocol === 'https:' && !u.port && THUMB_HOSTS.test(u.hostname); } catch { return false; } };
async function saveThumb(sb: Sb, s: Sub, src: string | null | undefined) {
  if (!src || !thumbOk(src)) return;
  try {
    const r = await fetch(src, { headers: { 'User-Agent': UA }, redirect: 'error', signal: AbortSignal.timeout(12_000) });
    const type = (r.headers.get('content-type') ?? '').split(';')[0];
    if (!r.ok || !['image/jpeg', 'image/png', 'image/webp'].includes(type)) return;
    const buf = new Uint8Array(await r.arrayBuffer());
    if (buf.length < 500 || buf.length > 1_000_000) return;
    const path = `${s.id}.${type.split('/')[1].replace('jpeg', 'jpg')}`;
    const { error } = await sb.storage.from('clip-thumbs').upload(path, buf, { contentType: type, upsert: true });
    if (error) return;
    const url = sb.storage.from('clip-thumbs').getPublicUrl(path).data.publicUrl as string;
    await sb.from('submissions').update({ thumb_url: `${url}?v=${Date.now().toString(36)}` }).eq('id', s.id);
  } catch { /* the card falls back to a plain cover */ }
}

// Check one submission, save the latest result and append the counters to the views history (0042).
async function check(sb: Sb, s: Sub) {
  // A creator can link several accounts on one platform: the post counts if any of them posted it (verified first).
  const { data: accs } = await sb.from('creator_platforms').select('handle, verified_at').eq('creator_id', s.creator_id).eq('platform', s.platform)
    .order('verified_at', { ascending: false, nullsFirst: false });
  const handles = ((accs ?? []) as { handle: string | null }[]).map((a) => String(a.handle ?? '').replace(/^@/, '')).filter(Boolean);
  const read = (h: string | null): Promise<Result> => s.platform === 'tiktok' ? tiktok(s.post_url, h)
    : s.platform === 'youtube' ? youtube(s.post_url, h)
    : s.platform === 'instagram' ? instagram(s.post_url, h)
    : Promise.resolve({ status: 'unreadable', note: 'Platform ini dicek manual' } as Result);
  // TikTok/YouTube read the post page once and compare the author; Instagram reads per account, so try each handle.
  let r: Result = await read(handles[0] ?? null);
  if (r.status === 'not_owner' && r.author && handles.some((h) => same(h, r.author))) r = { ...r, status: r.views == null ? 'unreadable' : 'ok', note: undefined };
  if (s.platform === 'instagram' && r.status === 'unreadable') {
    for (const h of handles.slice(1)) { const x = await read(h); if (x.status === 'ok') { r = x; break; } }
  }
  if (r.status === 'not_owner' && handles.length > 1) r = { ...r, note: `Diposting oleh @${r.author}, bukan akun kreator (${handles.map((h) => '@' + h).join(', ')})` };
  // tikwm sometimes answers 0 or stale counters. Views never go down, so a lower tikwm reading is dropped:
  // nothing is saved, the last good reading stays, and the next sweep tries again.
  if (r.details?.source === 'tikwm' && r.views != null) {
    const { data: last } = await sb.from('submission_checks').select('*').eq('submission_id', s.id).maybeSingle();
    if (last?.views != null && r.views < last.views) return last;
  }
  const row = { submission_id: s.id, status: r.status, author: r.author ?? null, views: r.views ?? null, likes: r.likes ?? null,
    comments: r.comments ?? null, shares: r.shares ?? null, note: r.note ?? null, checked_at: new Date().toISOString(),
    ...(r.posted_at ? { posted_at: r.posted_at } : {}),     // keep an earlier reading when this one has no date
    ...(r.details && Object.keys(r.details).length ? { details: r.details } : {}) };
  const { error } = await sb.from('submission_checks').upsert(row);
  if (error) return null;
  if (!s.thumb_url && r.status !== 'not_found') {
    await saveThumb(sb, s, r.thumb ?? (s.platform === 'tiktok' ? await ttOembedThumb(s.post_url) : null));
  }
  if (row.views != null || row.status === 'not_found') {
    await sb.from('submission_check_log').insert({ submission_id: s.id, status: row.status, views: row.views, likes: row.likes,
      comments: row.comments, shares: row.shares, saves: r.details?.saves ?? null, checked_at: row.checked_at });
  }
  // A clean reading also counts as the clip's raw views in the brand report (0044); qualified views stay admin-paid.
  if (row.status === 'ok' && row.views != null) {
    await sb.rpc('record_check_metrics', { p_submission_id: s.id, p_views: row.views, p_likes: row.likes, p_comments: row.comments, p_shares: row.shares });
  }
  return row;
}

Deno.serve(async (req) => {
  if (req.method === 'OPTIONS') return new Response(null, { headers: cors });
  if (req.method !== 'POST') return json(405, { error: 'method_not_allowed' });
  const sb = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, { auth: { persistSession: false } });
  const body = await req.json().catch(() => ({}));

  // Scheduled sweep (cron, every 20 minutes, 8 per run): re-check open clips whose last check is 6+ hours old.
  const secret = req.headers.get('x-dispatch-secret');
  if (secret) {
    const { data: ok } = await sb.rpc('verify_fetch_metrics_secret', { p_secret: secret });
    if (ok !== true) return json(401, { error: 'unauthorized' });
    const { data: ids } = await sb.rpc('due_submission_checks', { p_limit: 8 });
    const list = ((ids ?? []) as (string | { due_submission_checks: string })[]).map((x) => typeof x === 'string' ? x : x.due_submission_checks);
    let done = 0;
    for (const id of list) {
      const { data: s } = await sb.from('submissions').select('id, creator_id, platform, post_url, thumb_url').eq('id', id).maybeSingle();
      if (s && await check(sb, s)) done++;
      await new Promise((r) => setTimeout(r, 800));   // be gentle with the platforms
    }
    return json(200, { swept: done, due: list.length });
  }

  // Creator (own submission) or admin.
  const { data: u } = await sb.auth.getUser((req.headers.get('authorization') ?? '').replace(/^Bearer\s+/i, ''));
  if (!u?.user) return json(401, { error: 'unauthorized' });
  const { submission_id } = body as { submission_id?: unknown };
  if (typeof submission_id !== 'string') return json(400, { error: 'submission_id_required' });
  const { data: s } = await sb.from('submissions').select('id, creator_id, platform, post_url, thumb_url').eq('id', submission_id).maybeSingle();
  if (!s) return json(404, { error: 'submission_not_found' });
  if (s.creator_id !== u.user.id) {
    const { data: me } = await sb.from('profiles').select('role').eq('id', u.user.id).maybeSingle();
    if (me?.role !== 'admin') return json(403, { error: 'forbidden' });
  }
  // One check per 30 seconds per submission.
  const { data: prev } = await sb.from('submission_checks').select('*').eq('submission_id', s.id).maybeSingle();
  if (prev && Date.now() - new Date(prev.checked_at).getTime() < 30_000) return json(200, prev);
  const row = await check(sb, s);
  return row ? json(200, row) : json(500, { error: 'save_failed' });
});
