// Payout recap card (1200x630) as a satori element tree. Shared by the discord-payout Edge Function.
// Plain objects in React-element shape, so no JSX/React is needed.
type El = { type: string; props: Record<string, unknown> };
const h = (type: string, style: Record<string, unknown>, ...children: unknown[]): El =>
  ({ type, props: { style: { display: 'flex', ...style }, children: children.length === 1 ? children[0] : children } });

const fmt = (n: number) => Math.round(n).toLocaleString('id-ID').replace(/,/g, '.');
const BULAN = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember'];
const HARI = ['Minggu', 'Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu'];
export const dateLong = (iso: string, withDay = true) => {
  const d = new Date(iso + 'T00:00:00Z');
  return `${withDay ? HARI[d.getUTCDay()] + ', ' : ''}${d.getUTCDate()} ${BULAN[d.getUTCMonth()]} ${d.getUTCFullYear()}`;
};
export const idNum = fmt;

function spark(week: number[], W: number, H: number) {
  const max = Math.max(...week, 1), n = week.length - 1;
  const pts = week.map((v, i) => [Math.round((i / n) * (W - 16)) + 8, Math.round(H - 10 - (v / max) * (H - 26))]);
  const d = pts.map((p, i) => (i ? 'L' : 'M') + p[0] + ' ' + p[1]).join(' ');
  const [lx, ly] = pts[pts.length - 1];
  return { type: 'svg', props: { width: W, height: H, viewBox: `0 0 ${W} ${H}`, children: [
    { type: 'path', props: { d: d + ` L ${lx} ${H} L 8 ${H} Z`, fill: 'rgba(84,160,241,0.16)' } },
    { type: 'path', props: { d, fill: 'none', stroke: '#7DB8F5', 'stroke-width': 3.5, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' } },
    { type: 'circle', props: { cx: lx, cy: ly, r: 6, fill: '#E2EFFD' } },
  ] } };
}

const ICON: Record<string, string> = {
  eye: 'M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12zM12 15a3 3 0 1 0 0-6 3 3 0 0 0 0 6z',
  film: 'M4 4h16v16H4zM8 4v16M16 4v16M4 9h4M4 15h4M16 9h4M16 15h4',
  user: 'M16 20v-1.5a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4V20M10 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7zM20 20v-1.5a4 4 0 0 0-3-3.9M15.5 4.1a3.5 3.5 0 0 1 0 6.8',
};
const icon = (k: string) => h('div', { width: 52, height: 52, borderRadius: 16, alignItems: 'center', justifyContent: 'center',
    background: 'rgba(85,160,241,0.12)', border: '1px solid rgba(164,204,248,0.25)' },
  { type: 'svg', props: { width: 26, height: 26, viewBox: '0 0 24 24', children:
    { type: 'path', props: { d: ICON[k], fill: 'none', stroke: '#A4CCF8', 'stroke-width': 2, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' } } } });
const row = (k: string, t: string, v: number) => h('div', { flex: 1, alignItems: 'center', gap: 18, padding: '0 26px', borderRadius: 22,
    background: 'linear-gradient(180deg,#141419,#0C0C10)', border: '1px solid rgba(255,255,255,0.08)' },
  icon(k),
  h('div', { flexDirection: 'column', flex: 1 },
    h('div', { fontSize: 17, color: '#8A8A94', fontWeight: 500 }, t),
    h('div', { fontSize: 40, fontWeight: 700, letterSpacing: -1, color: '#F4F4F5', marginTop: 2 }, fmt(v))));

export type CardData = { day: string; views: number; clips: number; creators: number; earned: number; week: number[] };
// logo: data URI of the white TAPP mark.
export function card(d: CardData, logo: string): El {
  return h('div', { width: 1200, height: 630, flexDirection: 'column', background: '#060608', fontFamily: 'Inter Tight', color: '#F4F4F5',
      padding: '40px 52px', position: 'relative', overflow: 'hidden' },
    h('div', { position: 'absolute', left: -200, top: -260, width: 760, height: 620, borderRadius: 600,
      background: 'radial-gradient(closest-side,rgba(37,128,235,0.35),rgba(37,128,235,0))' }),
    h('div', { alignItems: 'center', justifyContent: 'space-between' },
      h('div', { alignItems: 'center', gap: 14 },
        { type: 'img', props: { src: logo, width: 38, height: 35 } },
        h('div', { fontSize: 28, fontWeight: 700, letterSpacing: -0.5 }, 'TAPP'),
        h('div', { marginLeft: 6, padding: '7px 14px', borderRadius: 999, fontSize: 15, fontWeight: 600, letterSpacing: 2, color: '#A4CCF8',
          border: '1px solid rgba(164,204,248,0.3)', background: 'rgba(85,160,241,0.08)' }, 'REKAP HARIAN')),
      h('div', { fontSize: 19, color: '#A1A1AA', fontWeight: 500 }, dateLong(d.day))),
    h('div', { marginTop: 28, gap: 20, flex: 1 },
      h('div', { flex: 1.45, flexDirection: 'column', borderRadius: 28, padding: '34px 36px 0', overflow: 'hidden',
          background: 'linear-gradient(160deg,rgba(37,128,235,0.30),rgba(12,101,196,0.08) 55%,#0B0B0F)', border: '1px solid rgba(164,204,248,0.35)' },
        h('div', { fontSize: 19, color: '#A4CCF8', fontWeight: 600 }, 'Dihasilkan creator hari ini'),
        h('div', { marginTop: 10, fontSize: 82, fontWeight: 700, letterSpacing: -3, color: '#F4F4F5' }, 'Rp' + fmt(d.earned)),
        h('div', { marginTop: 8, fontSize: 20, color: '#A1A1AA' }, `dari ${fmt(d.creators)} creator · ${fmt(d.clips)} klip baru`),
        h('div', { marginTop: 'auto', flexDirection: 'column' },
          h('div', { fontSize: 14, color: '#71717A', fontWeight: 600, letterSpacing: 1.5, marginBottom: 4 }, 'VIEWS 7 HARI'),
          spark(d.week, 562, 120))),
      h('div', { flex: 1, flexDirection: 'column', gap: 14 },
        row('eye', 'Qualified views', d.views),
        row('film', 'Klip diupload', d.clips),
        row('user', 'Creator menghasilkan', d.creators))),
    h('div', { marginTop: 22, justifyContent: 'space-between', fontSize: 17, color: '#71717A' },
      h('div', {}, 'tappcreators.com/campaigns'), h('div', {}, 'Clip jadi penghasilan')),
  );
}
