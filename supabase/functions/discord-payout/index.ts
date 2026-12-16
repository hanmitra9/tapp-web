// discord-payout — daily payout recap for the #payout channel (0089).
//   POST { day: 'YYYY-MM-DD', force?: boolean, preview?: boolean } with x-dispatch-secret (called from the database).
//   Renders the TAPP recap card (satori -> resvg) and posts it with the day's numbers to the payout webhook.
//   Days without activity are skipped unless force. preview returns the PNG (base64) instead of posting.
import { createClient } from 'npm:@supabase/supabase-js@2';
import satori from 'npm:satori@0.10.14';
import { initWasm, Resvg } from 'npm:@resvg/resvg-wasm@2.6.2';
import { card, dateLong, idNum, type CardData } from './card.ts';

const json = (status: number, body: unknown) => new Response(JSON.stringify(body), { status, headers: { 'Content-Type': 'application/json' } });
const FONT = 'https://fonts.gstatic.com/s/intertight/v9/NGSnv5HMAFg6IuGlBNMjxJEL2VmU3NS7Z2mj';
const WEIGHTS: [string, number][] = [['PQ-qXA', 500], ['0QiqXA', 600], ['6AiqXA', 700]];

type Font = { name: string; data: ArrayBuffer; weight: number; style: 'normal' };
let wasm: Promise<void> | null = null;   // resvg can be initialised only once per isolate
let ready: Promise<{ fonts: Font[]; logo: string }> | null = null;
function setup() {
  ready ??= (async () => {
    await (wasm ??= initWasm(fetch('https://cdn.jsdelivr.net/npm/@resvg/resvg-wasm@2.6.2/index_bg.wasm')));
    const fonts = await Promise.all(WEIGHTS.map(async ([f, weight]) =>
      ({ name: 'Inter Tight', data: await (await fetch(`${FONT}${f}.ttf`)).arrayBuffer(), weight, style: 'normal' as const })));
    const svg = await (await fetch('https://tappcreators.com/assets/tapp-mark-white.svg')).text();
    return { fonts, logo: 'data:image/svg+xml;base64,' + btoa(unescape(encodeURIComponent(svg))) };
  })();
  ready.catch(() => { ready = null; });
  return ready;
}

async function render(d: CardData) {
  const { fonts, logo } = await setup();
  const svg = await satori(card(d, logo) as never, { width: 1200, height: 630, fonts });
  return new Resvg(svg, { fitTo: { mode: 'width', value: 1200 } }).render().asPng();
}

Deno.serve(async (req) => {
  if (req.method !== 'POST') return json(405, { error: 'method_not_allowed' });
  const sb = createClient(Deno.env.get('SUPABASE_URL')!, Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!, { auth: { persistSession: false } });
  const { data: ok } = await sb.rpc('verify_fetch_metrics_secret', { p_secret: req.headers.get('x-dispatch-secret') });
  if (ok !== true) return json(401, { error: 'unauthorized' });
  const { day, force, preview } = (await req.json().catch(() => ({}))) as { day?: string; force?: boolean; preview?: boolean };
  if (typeof day !== 'string' || !/^\d{4}-\d{2}-\d{2}$/.test(day)) return json(400, { error: 'day_required' });

  const { data: p, error } = await sb.rpc('discord_payout_payload', { p_day: day });
  if (error) return json(500, { error: error.message });
  const d = { day, views: Number(p.views), clips: Number(p.clips), creators: Number(p.creators), earned: Number(p.earned),
    week: (p.week as number[]).map(Number) };
  if (!force && !preview && d.views === 0 && d.clips === 0 && d.earned === 0) return json(200, { skipped: 'no_activity' });

  const png = await render(d);
  if (preview) {
    let s = ''; for (let i = 0; i < png.length; i += 0x8000) s += String.fromCharCode(...png.subarray(i, i + 0x8000));
    return json(200, { png: btoa(s) });
  }
  if (!p.webhook_url) return json(200, { skipped: 'discord_off' });

  // TAPP's own wording: one sentence with the money, one line with the numbers behind it.
  const content = [
    `**Rekap harian TAPP · ${dateLong(day, false)}**`,
    d.earned > 0 ? `**Rp${idNum(d.earned)}** masuk ke saldo ${idNum(d.creators)} clipper hari ini.` : 'Belum ada pembayaran hari ini.',
    `${idNum(d.views)} views lolos verifikasi · ${idNum(d.clips)} klip baru`,
    '',
    'Campaign yang masih buka: https://tappcreators.com/campaigns',
    ...(p.mention_all ? ['', '@everyone'] : []),
  ].join('\n');
  const form = new FormData();
  form.append('payload_json', JSON.stringify({
    username: 'TAPP', content,
    flags: 4,   // SUPPRESS_EMBEDS: no link preview under the message; the attached card still shows
    allowed_mentions: { parse: p.mention_all ? ['everyone'] : [] },
    attachments: [{ id: 0, filename: `tapp-payout-${day}.png` }],
  }));
  form.append('files[0]', new Blob([png], { type: 'image/png' }), `tapp-payout-${day}.png`);
  const r = await fetch(`${p.webhook_url}?wait=true`, { method: 'POST', body: form });
  if (!r.ok) return json(502, { status: r.status, body: (await r.text()).slice(0, 300) });
  return json(200, { posted: (await r.json()).id });
});
