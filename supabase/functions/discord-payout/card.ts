// Payout recap card (1200x620) as a satori element tree. Shared by the discord-payout Edge Function.
// Plain objects in React-element shape, so no JSX/React is needed.
type El = { type: string; props: Record<string, unknown> };
const h = (type: string, style: Record<string, unknown>, ...children: unknown[]): El =>
  ({ type, props: { style: { display: 'flex', ...style }, children: children.length === 1 ? children[0] : children } });

export const LOGO = 'data:image/svg+xml;base64,PHN2ZyB4bWxucz0iaHR0cDovL3d3dy53My5vcmcvMjAwMC9zdmciIHZpZXdCb3g9IjExLjkgOS42IDQ5Mi43IDQ1Ni42Ij48dGl0bGU+VEFQUDwvdGl0bGU+PHBhdGggZmlsbD0iI0ZGRkZGRiIgZD0iTTMwNiwxOTZDMzAyLDE5NSAyOTYsMTk5IDI5MSwyMDBDMjg2LDIwMSAyODEsMjAzIDI3NiwyMDRDMjcxLDIwNSAyNjYsMjA2IDI2MSwyMDdDMjU2LDIwOCAyNTEsMjEwIDI0NiwyMTFDMjQxLDIxMiAyMzYsMjE0IDIzMSwyMTZDMjI3LDIxNyAyMjIsMjE5IDIxNywyMjJDMjEzLDIyNCAyMDgsMjI2IDIwNCwyMjlDMTk5LDIzMiAxOTUsMjM1IDE5MSwyMzhDMTg3LDI0MSAxODMsMjQ1IDE3OSwyNDlDMTc2LDI1MiAxNzMsMjU3IDE3MCwyNjFDMTY3LDI2NiAxNjUsMjcwIDE2MywyNzVDMTYxLDI4MCAxNjAsMjg1IDE1OSwyOTBDMTU4LDI5NSAxNTcsMzAwIDE1NywzMDZDMTU3LDMxMSAxNTcsMzE3IDE1NywzMjJDMTU3LDMyOCAxNTcsMzMzIDE1NywzMzlDMTU3LDM0NCAxNTcsMzUwIDE1NywzNTVDMTU3LDM2MSAxNTcsMzY2IDE1NywzNzJDMTU3LDM3NyAxNTcsMzgzIDE1NywzODhDMTU3LDM5NCAxNTcsMzk5IDE1Nyw0MDVDMTU3LDQxMCAxNTcsNDE2IDE1Nyw0MjJDMTU3LDQyNyAxNTcsNDMzIDE1Nyw0MzhDMTU3LDQ0NCAxNTYsNDUwIDE1OCw0NTRDMTYwLDQ1OSAxNjUsNDYzIDE2OSw0NjVDMTczLDQ2NyAxODAsNDY2IDE4NSw0NjVDMTkwLDQ2NCAxOTQsNDYxIDE5OSw0NThDMjAzLDQ1NiAyMDcsNDUyIDIxMSw0NDlDMjE1LDQ0NiAyMjAsNDQyIDIyNCw0MzlDMjI4LDQzNiAyMzIsNDMyIDIzNiw0MjlDMjQwLDQyNiAyNDQsNDIyIDI0OCw0MTlDMjUyLDQxNSAyNTcsNDEyIDI2MSw0MDlDMjY1LDQwNiAyNjksNDAyIDI3MywzOTlDMjc3LDM5NSAyODIsMzkyIDI4NiwzODhDMjg5LDM4NSAyOTMsMzgwIDI5NiwzNzZDMjk5LDM3MiAzMDIsMzY4IDMwNSwzNjNDMzA3LDM1OSAzMDksMzU0IDMxMSwzNDlDMzEyLDM0NCAzMTMsMzM5IDMxNCwzMzRDMzE1LDMyOSAzMTYsMzI0IDMxNywzMTlDMzE4LDMxNCAzMTksMzA4IDMxOSwzMDNDMzE5LDI5OCAzMTksMjkyIDMxOSwyODZDMzE5LDI4MSAzMTksMjc1IDMxOSwyNzBDMzE5LDI2NCAzMTksMjU5IDMxOSwyNTNDMzE5LDI0OCAzMTksMjQyIDMxOSwyMzdDMzE5LDIzMSAzMTksMjI2IDMxOSwyMjBDMzE5LDIxNSAzMjAsMjA4IDMxOCwyMDRDMzE2LDIwMCAzMTAsMTk3IDMwNiwxOTZaIi8+PHBhdGggZmlsbD0iI0ZGRkZGRiIgZD0iTTE2NCwxMEMxNTYsMTEgMTQ4LDEzIDE0MCwxNkMxMzMsMTkgMTI1LDIyIDExOCwyN0MxMTIsMzEgMTA1LDM3IDEwMCw0M0M5NCw0OSA4OSw1NiA4NCw2M0M3OSw3MCA3NCw3NyA3MCw4M0M2NSw5MCA2MCw5NyA1NSwxMDRDNTAsMTEwIDQ1LDExNyA0MCwxMjRDMzUsMTMxIDMxLDEzNyAyNiwxNDRDMjEsMTUxIDEyLDE1OCAxMiwxNjRDMTEsMTcxIDE3LDE3OCAyMywxODFDMjksMTg0IDQwLDE4MCA0OSwxODBDNTgsMTgwIDY3LDE4MCA3NSwxODBDODQsMTgwIDkyLDE3OSAxMDEsMTc5QzExMCwxNzkgMTE5LDE3OSAxMjcsMTc5QzEzNiwxNzkgMTQ1LDE3OCAxNTMsMTc4QzE2MiwxNzggMTcxLDE3OCAxODAsMTc4QzE4OCwxNzggMTk3LDE3NyAyMDUsMTc3QzIxNCwxNzcgMjIzLDE3NyAyMzIsMTc3QzI0MCwxNzcgMjQ5LDE3NiAyNTcsMTc2QzI2NiwxNzYgMjc1LDE3NiAyODQsMTc2QzI5MiwxNzYgMzAxLDE3NSAzMTAsMTc1QzMxOCwxNzUgMzI3LDE3NSAzMzYsMTc1QzM0NCwxNzUgMzUzLDE3NCAzNjEsMTczQzM2OSwxNzIgMzc3LDE3MCAzODUsMTY3QzM5MywxNjQgNDAwLDE2MCA0MDYsMTU2QzQxMywxNTEgNDIwLDE0NiA0MjYsMTQwQzQzMiwxMzQgNDM4LDEyOCA0NDQsMTIxQzQ0OSwxMTUgNDU1LDEwOCA0NjAsMTAyQzQ2NSw5NSA0NzAsODkgNDc1LDgyQzQ4MCw3NSA0ODQsNjggNDg5LDYxQzQ5Myw1NCA1MDAsNDggNTAyLDQxQzUwNSwzMyA1MDYsMjIgNTAyLDE3QzQ5OCwxMiA0ODcsMTEgNDc5LDEwQzQ3MSw5IDQ2MiwxMCA0NTMsMTBDNDQ0LDEwIDQzNSwxMCA0MjcsMTBDNDE4LDEwIDQwOSwxMCA0MDAsMTBDMzkyLDEwIDM4MywxMCAzNzQsMTBDMzY1LDEwIDM1NywxMCAzNDgsMTBDMzM5LDEwIDMzMCwxMCAzMjIsMTBDMzEzLDEwIDMwNCwxMCAyOTUsMTBDMjg3LDEwIDI3OCwxMCAyNjksMTBDMjYwLDEwIDI1MiwxMCAyNDMsMTBDMjM0LDEwIDIyNSwxMCAyMTYsMTBDMjA4LDEwIDE5OSwxMCAxOTAsMTBDMTgyLDEwIDE3Miw5IDE2NCwxMFoiLz48L3N2Zz4K';
const fmt = (n: number) => Math.round(n).toLocaleString('id-ID').replace(/,/g, '.');
const BULAN = ['Januari', 'Februari', 'Maret', 'April', 'Mei', 'Juni', 'Juli', 'Agustus', 'September', 'Oktober', 'November', 'Desember'];
const HARI = ['Minggu', 'Senin', 'Selasa', 'Rabu', 'Kamis', 'Jumat', 'Sabtu'];
export const dateLong = (iso: string, withDay = true) => {
  const d = new Date(iso + 'T00:00:00Z');
  return `${withDay ? HARI[d.getUTCDay()] + ', ' : ''}${d.getUTCDate()} ${BULAN[d.getUTCMonth()]} ${d.getUTCFullYear()}`;
};
export const idNum = fmt;

function spark(week: number[]) {
  const W = 330, H = 120, max = Math.max(...week, 1), n = week.length - 1;
  const pts = week.map((v, i) => [Math.round((i / n) * (W - 16)) + 8, Math.round(H - 12 - (v / max) * (H - 30))]);
  const d = pts.map((p, i) => (i ? 'L' : 'M') + p[0] + ' ' + p[1]).join(' ');
  const [lx, ly] = pts[pts.length - 1];
  return { type: 'svg', props: { width: W, height: H, viewBox: `0 0 ${W} ${H}`, style: { position: 'absolute', right: 18, bottom: 10 }, children: [
    { type: 'path', props: { d: d + ` L ${lx} ${H} L 8 ${H} Z`, fill: 'rgba(84,160,241,0.18)' } },
    { type: 'path', props: { d, fill: 'none', stroke: '#7DB8F5', 'stroke-width': 4, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' } },
    { type: 'circle', props: { cx: lx, cy: ly, r: 7, fill: '#E2EFFD' } },
  ] } };
}

const label = (t: string) => h('div', { fontSize: 18, color: '#A1A1AA', fontWeight: 500, alignItems: 'center', gap: 8 }, t);
const tile = (style: Record<string, unknown>, ...c: unknown[]) =>
  h('div', { flexDirection: 'column', justifyContent: 'center', borderRadius: 22, padding: '0 30px', border: '1px solid rgba(255,255,255,0.09)',
    background: 'linear-gradient(180deg,#15151B,#0C0C10)', position: 'relative', overflow: 'hidden', ...style }, ...c);

export function card(d: { day: string; views: number; clips: number; creators: number; earned: number; week: number[] }): El {
  return h('div', { width: 1200, height: 620, flexDirection: 'column', background: '#060608', fontFamily: 'Inter Tight', color: '#F4F4F5',
      padding: '44px 56px', position: 'relative', overflow: 'hidden' },
    h('div', { position: 'absolute', left: 150, right: 150, bottom: -300, height: 420, borderRadius: 400,
      background: 'radial-gradient(closest-side,rgba(37,128,235,0.55),rgba(37,128,235,0))' }),
    h('div', { alignItems: 'center', justifyContent: 'space-between' },
      h('div', { alignItems: 'center', gap: 14 },
        { type: 'img', props: { src: LOGO, width: 40, height: 37 } },
        h('div', { fontSize: 30, fontWeight: 700, letterSpacing: -0.5 }, 'TAPP')),
      h('div', { fontSize: 20, color: '#A1A1AA', fontWeight: 500 }, dateLong(d.day))),
    h('div', { marginTop: 30, fontSize: 46, fontWeight: 700, letterSpacing: -1, gap: 14 },
      h('div', { color: '#7DB8F5' }, 'AKTIVITAS'), h('div', {}, 'CLIPPING')),
    h('div', { marginTop: 26, gap: 20, height: 205 },
      tile({ flex: 1.9, background: 'linear-gradient(135deg,rgba(37,128,235,0.38),rgba(12,101,196,0.12) 55%,#0C0C10)', border: '1px solid rgba(164,204,248,0.35)' },
        spark(d.week),
        label('Total Views'),
        h('div', { fontSize: 72, fontWeight: 700, letterSpacing: -2, marginTop: 6, color: '#E2EFFD' }, fmt(d.views)),
        h('div', { fontSize: 16, color: '#8A8A94' }, 'Qualified views hari ini')),
      tile({ flex: 1 },
        label('Total Klip'),
        h('div', { fontSize: 64, fontWeight: 700, letterSpacing: -2, marginTop: 6 }, fmt(d.clips)),
        h('div', { fontSize: 16, color: '#8A8A94' }, 'Klip diupload'))),
    h('div', { marginTop: 20, gap: 20, height: 150 },
      tile({ flex: 1 },
        label('Creator yang Menghasilkan Uang'),
        h('div', { fontSize: 56, fontWeight: 700, letterSpacing: -1.5, marginTop: 4 }, fmt(d.creators))),
      tile({ flex: 1.25, background: 'linear-gradient(135deg,rgba(37,128,235,0.38),rgba(12,101,196,0.1) 60%,#0C0C10)', border: '1px solid rgba(164,204,248,0.35)' },
        label('Total Dihasilkan Creator'),
        h('div', { fontSize: 56, fontWeight: 700, letterSpacing: -1.5, marginTop: 4, color: '#7DB8F5' }, 'Rp ' + fmt(d.earned)))),
  );
}
