import { useState } from 'react';
import { runBriefCheck, type BriefCheck, type BriefItem } from '../lib/api';
import { ago } from '../lib/format';

// Brief check (0109): one line per brief point, failures first.
export const BRIEF: Record<BriefCheck['verdict'], { label: string; tone: string }> = {
  pass: { label: 'Sesuai brief', tone: 'success' }, fail: { label: 'Melanggar brief', tone: 'danger' },
  unsure: { label: 'Perlu dicek', tone: 'warning' }, error: { label: 'Cek brief gagal', tone: '' },
};
const MARK: Record<BriefItem['verdict'], { sign: string; tone: string }> = { ok: { sign: '✓', tone: 'success' }, fail: { sign: '✗', tone: 'danger' }, unsure: { sign: '?', tone: 'warning' } };
const KIND: Record<BriefItem['kind'], string> = { do: 'Wajib', dont: 'Dilarang', rule: 'Syarat', meta: 'Data' };
const ORDER = { fail: 0, unsure: 1, ok: 2 };

export function briefCounts(b: BriefCheck) {
  return { fail: b.items.filter((i) => i.verdict === 'fail').length, unsure: b.items.filter((i) => i.verdict === 'unsure').length, total: b.items.length };
}
export function BriefBadge({ b }: { b: BriefCheck }) {
  const n = briefCounts(b);
  const extra = b.verdict === 'fail' ? ` · ${n.fail}` : b.verdict === 'unsure' ? ` · ${n.unsure}` : '';
  return <span className={`badge ${BRIEF[b.verdict].tone}`}>{BRIEF[b.verdict].label}{extra}</span>;
}
export function BriefItems({ items, onlyIssues = false }: { items: BriefItem[]; onlyIssues?: boolean }) {
  const list = items.filter((i) => !onlyIssues || i.verdict !== 'ok').sort((a, b) => ORDER[a.verdict] - ORDER[b.verdict]);
  if (!list.length) return null;
  return (
    <ul className="brief-items">
      {list.map((i, k) => (
        <li key={k}>
          <span className={`badge ${MARK[i.verdict].tone}`} aria-label={i.verdict}>{MARK[i.verdict].sign}</span>
          <div><b>{i.rule}</b> <span className="sub">· {KIND[i.kind]}</span><br /><span className="sub">{i.reason}</span></div>
        </li>
      ))}
    </ul>
  );
}

export function BriefPanel({ id, initial }: { id: string; initial: BriefCheck | null }) {
  const [b, setB] = useState(initial);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const again = async () => {
    setBusy(true); setErr(null);
    try { setB(await runBriefCheck(id)); } catch (e) { setErr((e as Error).message); } finally { setBusy(false); }
  };
  return (
    <div className="section">
      <h3>Cek brief</h3>
      {b ? (
        <>
          <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
            <BriefBadge b={b} />
            <span className="sub">{b.watched ? 'Video ditonton' : 'Video tidak bisa dibuka, dinilai dari data postingan'} · dicek {ago(b.checked_at)}</span>
          </div>
          {b.summary ? <p style={{ margin: '8px 0 0' }}>{b.summary}</p> : null}
          {b.verdict === 'error' ? <p className="sub" style={{ margin: '6px 0 0' }}>Gagal ({b.attempts}×): {b.error}</p> : null}
          <BriefItems items={b.items} />
        </>
      ) : <p className="sub" style={{ margin: 0 }}>Belum dicek. Bot mengecek semua klip otomatis tiap 10 menit.</p>}
      {err ? <div className="notice error" style={{ marginTop: 8 }}>{err}</div> : null}
      <button className="btn secondary" style={{ marginTop: 10 }} onClick={again} disabled={busy}>{busy ? 'Menonton video…' : b ? 'Cek ulang brief' : 'Cek brief sekarang'}</button>
    </div>
  );
}
