// hashtag-stats — read the public counters for each campaign hashtag (videos using it, total views) on TikTok and
// YouTube, and append one row per platform to campaign_hashtag_stats for the brand report (0043).
// YouTube: with the YOUTUBE_API_KEY secret the Data API is used (views of up to 200 videos); without it the public
// hashtag page is read (YouTube's own video total, views of the videos listed on the first page).
// Instagram shows no public view totals for a hashtag, so it is not read.
//   POST with x-dispatch-secret (hourly cron; each campaign is read at most every 6 hours)
//   POST { campaign_id } with an admin's session JWT: read that campaign now ("Perbarui sekarang" in admin).
import { createClient } from 'npm:@supabase/supabase-js@2';

const cors = {
  'Access-Control-Allow-Origin': '*',
  'Access-Control-Allow-Headers': 'authorization, apikey, content-type, x-client-info, x-dispatch-secret',
  'Access-Control-Allow-Methods': 'POST, OPTIONS',
};
const json = (status: number, body: unknown) => new Response(JSON.stringify(body), { status, headers: { ...cors, 'Content-Type': 'application/json' } });
const UA = 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36';

async function tiktokTag(tag: string): Promise<{ videos: number; views: number } | null> {
  try {
    const r = await fetch(`https://www.tiktok.com/api/challenge/detail/?challengeName=${encodeURIComponent(tag)}&aid=1988`,
      { headers: { 'User-Agent': UA, Referer: `https://www.tiktok.com/tag/${encodeURIComponent(tag)}`, 'Accept-Language': 'id,en;q=0.8' }, signal: AbortSignal.timeout(12_000) });
    if (!r.ok) return null;
    const d = await r.json();
    const s2 = d?.challengeInfo?.statsV2, s = d?.challengeInfo?.challenge?.stats;
    if (!s2 && !s) return { videos: 0, views: 0 };          // hashtag not used yet
    return { videos: Number(s2?.videoCount ?? s?.videoCount ?? 0), views: Number(s2?.viewCount ?? s?.viewCount ?? 0) };
  } catch { return null; }
}

// YouTube: search videos mentioning #tag (up to 4 pages of 50), keep the ones whose title/description/tags really carry
// the hashtag, and sum their views. Quota: 100 units per search page + 1 per 50 videos, so ≤ ~410 units per reading.
const YT_PAGES = 4;
async function youtubeTag(tag: string): Promise<{ videos: number; views: number } | null> {
  const key = Deno.env.get('YOUTUBE_API_KEY');
  if (!key) return youtubeTagPage(tag);
  const want = `#${tag.toLowerCase()}`;
  try {
    const ids: string[] = [];
    let pageToken = '';
    for (let i = 0; i < YT_PAGES; i++) {
      const q = new URLSearchParams({ part: 'id', type: 'video', maxResults: '50', q: want, key, ...(pageToken ? { pageToken } : {}) });
      const r = await fetch(`https://www.googleapis.com/youtube/v3/search?${q}`, { signal: AbortSignal.timeout(12_000) });
      if (!r.ok) return null;
      const d = await r.json() as { items?: { id?: { videoId?: string } }[]; nextPageToken?: string };
      for (const it of d.items ?? []) if (it.id?.videoId && /^[\w-]{11}$/.test(it.id.videoId)) ids.push(it.id.videoId);
      if (!d.nextPageToken) break;
      pageToken = d.nextPageToken;
    }
    let videos = 0, views = 0;
    const unique = [...new Set(ids)];
    for (let i = 0; i < unique.length; i += 50) {
      const q = new URLSearchParams({ part: 'snippet,statistics', id: unique.slice(i, i + 50).join(','), key });
      const r = await fetch(`https://www.googleapis.com/youtube/v3/videos?${q}`, { signal: AbortSignal.timeout(12_000) });
      if (!r.ok) return null;
      const d = await r.json() as { items?: { snippet?: { title?: string; description?: string; tags?: string[] }; statistics?: { viewCount?: string } }[] };
      for (const v of d.items ?? []) {
        const text = `${v.snippet?.title ?? ''} ${v.snippet?.description ?? ''} ${(v.snippet?.tags ?? []).map((t) => `#${t}`).join(' ')}`.toLowerCase();
        if (!new RegExp(`${want.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')}(?![\\p{L}\\p{N}_])`, 'u').test(text)) continue;
        const n = Number(v.statistics?.viewCount ?? 0);
        videos++; views += Number.isFinite(n) && n > 0 ? n : 0;
      }
    }
    return { videos, views };
  } catch { return null; }
}

// "14K videos" → 14000 (the page is asked for in English so the format is fixed).
const ytCount = (s: string) => {
  const m = s.replace(/,/g, '').match(/^([\d.]+)\s*([KMB]?)$/i);
  if (!m) return null;
  const n = Number(m[1]) * ({ K: 1e3, M: 1e6, B: 1e9 }[m[2].toUpperCase() as 'K' | 'M' | 'B'] ?? 1);
  return Number.isFinite(n) ? Math.round(n) : null;
};
// No API key: youtube.com/hashtag/<tag>. The header carries YouTube's video total; views are summed over the
// videos listed on the page (all of them for a small campaign hashtag, the first ~20 otherwise).
async function youtubeTagPage(tag: string): Promise<{ videos: number; views: number } | null> {
  try {
    const r = await fetch(`https://www.youtube.com/hashtag/${encodeURIComponent(tag)}?hl=en&gl=ID`,
      { headers: { 'User-Agent': UA, 'Accept-Language': 'en' }, signal: AbortSignal.timeout(12_000) });
    if (!r.ok) return null;
    const html = await r.text();
    if (html.length > 3_000_000 || !html.includes('ytInitialData')) return null;
    const total = ytCount(html.match(/"content":"([\d.,]+[KMB]?) videos?\b/i)?.[1] ?? '');
    const seen = new Set<string>();
    let views = 0;
    const parts = html.split('"videoRenderer":{"videoId":"');
    for (const part of parts.slice(1)) {
      const id = part.slice(0, 11);
      if (!/^[\w-]{11}$/.test(id) || seen.has(id)) continue;
      seen.add(id);
      const v = part.match(/"viewCountText":\{"simpleText":"([\d,]+) views?"/)?.[1];
      if (v) views += Number(v.replace(/,/g, ''));
    }
    return { videos: Math.max(total ?? 0, seen.size), views };
  } catch { return null; }
}

Deno.serve(async (req) => {
  if (req.method === 'OPTIONS') return new Response(null, { headers: cors });
  if (req.method !== 'POST') return json(405, { error: 'method_not_allowed' });
  const sb = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, { auth: { persistSession: false } });

  let jobs: { campaign_id: string; hashtag: string }[] = [];
  const secret = req.headers.get('x-dispatch-secret');
  if (secret) {
    const { data: ok } = await sb.rpc('verify_fetch_metrics_secret', { p_secret: secret });
    if (ok !== true) return json(401, { error: 'unauthorized' });
    const { data } = await sb.rpc('due_hashtag_campaigns');
    jobs = (data ?? []) as typeof jobs;
  } else {
    const { data: u } = await sb.auth.getUser((req.headers.get('authorization') ?? '').replace(/^Bearer\s+/i, ''));
    if (!u?.user) return json(401, { error: 'unauthorized' });
    const { data: me } = await sb.from('profiles').select('role').eq('id', u.user.id).maybeSingle();
    if (me?.role !== 'admin') return json(403, { error: 'forbidden' });
    const { campaign_id } = await req.json().catch(() => ({}));
    const { data: c } = await sb.from('campaigns').select('id, hashtag').eq('id', campaign_id ?? '').maybeSingle();
    if (!c?.hashtag) return json(400, { error: 'no_hashtag' });
    jobs = [{ campaign_id: c.id, hashtag: c.hashtag }];
  }

  const out = [];
  for (const j of jobs) {
    const [tt, yt] = await Promise.all([tiktokTag(j.hashtag), youtubeTag(j.hashtag)]);
    for (const [platform, s] of [['tiktok', tt], ['youtube', yt]] as const) {
      if (!s) continue;
      const row = { campaign_id: j.campaign_id, hashtag: j.hashtag, platform, video_count: s.videos, view_count: s.views };
      await sb.from('campaign_hashtag_stats').insert(row);
      out.push(row);
    }
    await new Promise((r) => setTimeout(r, 800));
  }
  return json(200, { read: out.length, due: jobs.length, rows: secret ? undefined : out });
});
