// discord-bot — posts as the TAPP Discord bot, into any channel the bot can see (webhooks are tied to one channel).
//   POST with x-dispatch-secret (called from the database):
//     { action: 'channels' }                               → text channels in the bot's servers
//     { action: 'post', channel_id, content, pin?, lock? } → send a message; pin it; lock = members can no longer write there
// Needs the DISCORD_BOT_TOKEN edge function secret.
import { createClient } from 'npm:@supabase/supabase-js@2';

const json = (status: number, body: unknown) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } });
const API = 'https://discord.com/api/v10';
// Send messages, send in threads, create public/private threads.
const LOCK = (1n << 11n) | (1n << 38n) | (1n << 35n) | (1n << 36n);
const SEND = 1n << 11n;

type Res = { ok: boolean; status: number; d: any };
async function dc(token: string, method: string, path: string, body?: unknown): Promise<Res> {
  const r = await fetch(API + path, {
    method,
    headers: { Authorization: `Bot ${token}`, 'Content-Type': 'application/json' },
    body: body === undefined ? undefined : JSON.stringify(body),
  });
  const t = await r.text();
  let d: unknown = null;
  try { d = t ? JSON.parse(t) : null; } catch { d = t; }
  return { ok: r.ok, status: r.status, d };
}

Deno.serve(async (req) => {
  if (req.method !== 'POST') return json(405, { error: 'method_not_allowed' });
  const sb = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, { auth: { persistSession: false } });
  const { data: ok } = await sb.rpc('verify_fetch_metrics_secret', { p_secret: req.headers.get('x-dispatch-secret') });
  if (ok !== true) return json(401, { error: 'unauthorized' });
  const token = Deno.env.get('DISCORD_BOT_TOKEN');
  if (!token) return json(200, { skipped: 'no_bot_token' });
  const b = (await req.json().catch(() => ({}))) as { action?: string; channel_id?: string; content?: string; pin?: boolean; lock?: boolean };

  if (b.action === 'channels') {
    const g = await dc(token, 'GET', '/users/@me/guilds');
    if (!g.ok) return json(502, { step: 'guilds', status: g.status, error: g.d });
    const out = [];
    for (const guild of g.d as { id: string; name: string }[]) {
      const c = await dc(token, 'GET', `/guilds/${guild.id}/channels`);
      if (!c.ok) { out.push({ guild: guild.name, error: c.status }); continue; }
      const cats = new Map((c.d as any[]).filter((x) => x.type === 4).map((x) => [x.id, x.name]));
      out.push({
        guild: guild.name,
        channels: (c.d as any[]).filter((x) => [0, 5, 15].includes(x.type))
          .map((x) => ({ id: x.id, name: x.name, category: cats.get(x.parent_id) ?? null })),
      });
    }
    return json(200, out);
  }

  if (b.action === 'post') {
    if (!/^\d{5,25}$/.test(b.channel_id ?? '') || !b.content?.trim()) return json(400, { error: 'channel_id_and_content_required' });
    const ch = b.channel_id!;
    const m = await dc(token, 'POST', `/channels/${ch}/messages`, { content: b.content, allowed_mentions: { parse: [] } });
    if (!m.ok) return json(502, { step: 'post', status: m.status, error: m.d });
    const out: Record<string, unknown> = { message_id: m.d.id };
    if (b.pin) {
      let p = await dc(token, 'PUT', `/channels/${ch}/messages/pins/${m.d.id}`);
      if (p.status === 404) p = await dc(token, 'PUT', `/channels/${ch}/pins/${m.d.id}`);
      out.pinned = p.ok ? true : { status: p.status, error: p.d };
    }
    if (b.lock) {
      const c = await dc(token, 'GET', `/channels/${ch}`);
      if (!c.ok) return json(502, { ...out, step: 'channel', status: c.status, error: c.d });
      const gid: string = c.d.guild_id;
      const ow = (c.d.permission_overwrites ?? []).find((o: { id: string }) => o.id === gid);
      const allow = BigInt(ow?.allow ?? '0') & ~LOCK;
      const deny = BigInt(ow?.deny ?? '0') | LOCK;
      const l = await dc(token, 'PUT', `/channels/${ch}/permissions/${gid}`, { type: 0, allow: String(allow), deny: String(deny) });
      out.locked = l.ok ? true : { status: l.status, error: l.d };
      // Keep the bot itself able to post announcements there.
      const me = await dc(token, 'GET', '/users/@me');
      if (l.ok && me.ok) await dc(token, 'PUT', `/channels/${ch}/permissions/${me.d.id}`, { type: 1, allow: String(SEND), deny: '0' });
    }
    return json(200, out);
  }

  return json(400, { error: 'unknown_action' });
});
