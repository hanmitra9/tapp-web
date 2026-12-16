import { useState } from 'react';
import { Link } from 'react-router-dom';
import { BRIEF, BriefBadge, BriefItems, briefCounts } from '../components/Brief';
import { briefCoverage, listBriefReport, listCampaigns, type BriefCheck, type Queue, type SubStatus } from '../lib/api';
import { ago, num } from '../lib/format';
import { useLoad } from '../lib/useLoad';

type Filter = BriefCheck['verdict'] | 'all';
const QUEUE_OF: Record<SubStatus, Queue> = { pending_review: 'review', flagged: 'flagged', approved: 'payable', tracking: 'payable', completed: 'paid', rejected: 'closed', needs_changes: 'closed' };
const FILTERS: { k: Filter; label: string }[] = [
  { k: 'fail', label: 'Melanggar' }, { k: 'unsure', label: 'Perlu dicek' }, { k: 'pass', label: 'Sesuai' }, { k: 'error', label: 'Gagal dicek' }, { k: 'all', label: 'Semua' },
];

// Brief report (0109): every submitted clip judged against each point of its campaign brief.
export function BriefReport() {
  const [campaign, setCampaign] = useState<string>('');
  const [filter, setFilter] = useState<Filter>('fail');
  const [open, setOpen] = useState<string | null>(null);
  const camps = useLoad(() => listCampaigns(['active', 'paused', 'ending', 'completed']), []);
  const rows = useLoad(() => listBriefReport(campaign || null, filter), [campaign, filter]);
  const all = useLoad(() => listBriefReport(campaign || null, 'all'), [campaign]);
  const cover = useLoad(() => briefCoverage(campaign || null), [campaign]);
  const count = (v: BriefCheck['verdict']) => all.data?.filter((r) => r.verdict === v).length ?? 0;

  return (
    <>
      <div className="page-head">
        <div><h1>Laporan brief</h1><p className="sub">Semua klip yang disubmit dicek ke setiap poin brief campaign: Gemini menonton videonya (dengan suara) dan membaca data postingan. Keputusan tetap di admin.</p></div>
        <select value={campaign} onChange={(e) => setCampaign(e.target.value)} style={{ maxWidth: 260 }} aria-label="Campaign">
          <option value="">Semua campaign</option>
          {camps.data?.map((c) => <option key={c.id} value={c.id}>{c.title}</option>)}
        </select>
      </div>
      <div className="stats">
        <div className="stat"><span className="v">{cover.data ? `${num(cover.data.checked)}/${num(cover.data.total)}` : '—'}</span><span className="l">Klip sudah dicek</span></div>
        <div className="stat"><span className="v">{num(count('fail'))}</span><span className="l">{BRIEF.fail.label}</span></div>
        <div className="stat"><span className="v">{num(count('unsure'))}</span><span className="l">{BRIEF.unsure.label}</span></div>
        <div className="stat"><span className="v">{num(count('pass'))}</span><span className="l">{BRIEF.pass.label}</span></div>
      </div>
      <div className="tabs" role="tablist" style={{ marginTop: 16 }}>
        {FILTERS.map((f) => <button key={f.k} role="tab" aria-selected={filter === f.k} className={`tab ${filter === f.k ? 'on' : ''}`} onClick={() => setFilter(f.k)}>{f.label}</button>)}
      </div>
      {rows.error ? <div className="notice error">{rows.error}</div> : null}
      {rows.data && !rows.data.length ? <div className="empty">Tidak ada klip di sini.</div> : null}
      {rows.data?.length ? (
        <div className="section panel">
          <table>
            <thead><tr><th>Klip</th><th>Hasil</th><th>Masalah</th><th>Dicek</th></tr></thead>
            <tbody>{rows.data.map((r) => {
              const n = briefCounts(r);
              const issues = r.items.filter((i) => i.verdict !== 'ok');
              return (
                <tr key={r.submission_id} style={{ verticalAlign: 'top' }}>
                  <td style={{ minWidth: 180 }}>
                    <b>@{r.sub?.creator_username ?? '—'}</b><br />
                    <span className="sub">{r.sub?.campaign_title ?? '—'} · {r.sub?.platform}</span><br />
                    {r.sub ? <><a href={r.sub.post_url} target="_blank" rel="noreferrer noopener">Buka postingan ↗</a> · <Link to={`/submissions?q=${QUEUE_OF[r.sub.status]}&id=${r.submission_id}`}>Buka submission</Link></> : null}
                  </td>
                  <td><BriefBadge b={r} />{!r.watched && r.verdict !== 'error' ? <><br /><span className="sub">tanpa video</span></> : null}</td>
                  <td style={{ maxWidth: 520 }}>
                    {r.summary ? <p style={{ margin: '0 0 6px' }}>{r.summary}</p> : null}
                    {r.verdict === 'error' ? <span className="sub">{r.error}</span> : null}
                    {issues.length ? (open === r.submission_id ? <BriefItems items={r.items} onlyIssues /> : (
                      <button className="linkish" style={{ all: 'unset', cursor: 'pointer', color: 'var(--blue-light)' }} onClick={() => setOpen(r.submission_id)}>
                        Lihat {n.fail ? `${n.fail} pelanggaran` : ''}{n.fail && n.unsure ? ' + ' : ''}{n.unsure ? `${n.unsure} perlu dicek` : ''}
                      </button>)) : null}
                  </td>
                  <td className="sub" style={{ whiteSpace: 'nowrap' }}>{ago(r.checked_at)}</td>
                </tr>
              );
            })}</tbody>
          </table>
        </div>
      ) : null}
    </>
  );
}
