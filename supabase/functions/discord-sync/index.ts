// discord-sync — keeps one Discord message per campaign up to date (0082).
//   POST { campaign_id, mode: 'post' | 'sync' } with x-dispatch-secret (called from the database).
//   'sync' edits the campaign's existing message (banner, rate, budget left, status…); if there is none yet it posts one,
//   but a message deleted in Discord is left deleted (0111). 'post' always posts a new message.
// The database can't send PATCH (pg_net has no PATCH), so the edit happens here.
import { createClient } from 'npm:@supabase/supabase-js@2';

const json = (status: number, body: unknown) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } });
const H = { 'Content-Type': 'application/json' };

Deno.serve(async (req) => {
  if (req.method !== 'POST') return json(405, { error: 'method_not_allowed' });
  const sb = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, { auth: { persistSession: false } });
  const { data: ok } = await sb.rpc('verify_fetch_metrics_secret', { p_secret: req.headers.get('x-dispatch-secret') });
  if (ok !== true) return json(401, { error: 'unauthorized' });
  const { campaign_id, mode } = (await req.json().catch(() => ({}))) as { campaign_id?: string; mode?: string };
  if (typeof campaign_id !== 'string') return json(400, { error: 'campaign_id_required' });

  const { data: d, error } = await sb.rpc('discord_sync_payload', { p_campaign_id: campaign_id });
  if (error) return json(500, { error: error.message });
  if (!d?.webhook_url) return json(200, { skipped: 'discord_off' });
  const base = String(d.webhook_url);
  const id: string | null = mode === 'post' ? null : (d.message_id ?? null);

  if (id) {
    const { username: _u, ...edit } = d.payload as Record<string, unknown>;
    const r = await fetch(`${base}/messages/${id}?with_components=true`, { method: 'PATCH', headers: H, body: JSON.stringify(edit) });
    // Gone in Discord (deleted by hand): stay quiet. Reposting here turned every campaign edit into a new message.
    if (r.status === 404) return json(200, { skipped: 'message_gone', id });
    if (!r.ok) return json(502, { status: r.status, body: (await r.text()).slice(0, 300) });
    return json(200, { edited: id });
  }
  if (d.status !== 'active' && d.status !== 'ending') return json(200, { skipped: 'not_active' });
  const r = await fetch(`${base}?wait=true&with_components=true`, { method: 'POST', headers: H, body: JSON.stringify(d.payload) });
  if (!r.ok) return json(502, { status: r.status, body: (await r.text()).slice(0, 300) });
  const m = await r.json();
  await sb.rpc('discord_set_message', { p_campaign_id: campaign_id, p_message_id: String(m.id) });
  return json(200, { posted: m.id });
});
