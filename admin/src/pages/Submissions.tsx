import { Founding } from '../lib/founding';
import { useEffect, useMemo, useRef, useState, type ReactNode } from 'react';
import { useOutletContext, useSearchParams } from 'react-router-dom';
import {
  fetchCheckLog, fetchChecks, fetchCreatorLogs, fetchHistory, runCheck, type SubmissionCheck, getSubmission, listSubmissions, creditSubmission, approveSubmission, proofUrl, readPublicViews, type PublicViews, qualifyViews, recordMetrics, reviewSubmission, forfeitSubmission, heldValue, getReviewPresets, setReviewPresets, type ReviewPresets,
  type AdminSubmission, type Queue, type SubStatus, fetchBriefChecks, fetchCaptionReqs, captionChecks, likeRate, type CaptionReq, type CheckDetails, fetchTopups, decideTopups,
} from '../lib/api';
import { fairness, previewEarnings, signals, typicalEngagement, type CheckPoint, type Fairness } from '../lib/engine';
import { BriefBadge, BriefPanel } from '../components/Brief';
import { adminError } from '../lib/errors';
import { ago, dt, idr, num, pct, toLocalInput } from '../lib/format';
import { useLoad } from '../lib/useLoad';

const STATUS: Record<SubStatus, { label: string; tone: string }> = {
  pending_review: { label: 'Menunggu review', tone: '' }, needs_changes: { label: 'Perlu revisi', tone: 'warning' },
  approved: { label: 'Diterima', tone: 'blue' }, tracking: { label: 'Diterima', tone: 'blue' }, flagged: { label: 'Ditandai', tone: 'warning' },
  rejected: { label: 'Ditolak', tone: 'danger' }, completed: { label: 'Masuk saldo', tone: 'success' },
};
const TABS: Record<'review' | 'performance', { q: Queue; label: string }[]> = {
  review: [{ q: 'review', label: 'Perlu review' }, { q: 'payable', label: 'Siap dibayar' }, { q: 'paid', label: 'Sudah dibayar' }, { q: 'topup', label: 'Views naik' }, { q: 'flagged', label: 'Ditandai' }, { q: 'closed', label: 'Ditolak / revisi' }],
  performance: [{ q: 'held', label: 'Ditahan (prioritas)' }, { q: 'metrics', label: 'Belum ada metrik' }, { q: 'tracking', label: 'Dilacak' }, { q: 'flagged', label: 'Ditandai' }],
};
const PRESETS: Partial<Record<SubStatus, string[]>> = {
  rejected: [
    'Konten tidak sesuai format yang diminta campaign.', 'Postingan dipublikasikan sebelum kreator bergabung.',
    'Diposting dari akun yang tidak terhubung ke TAPP.', 'Konten melanggar panduan brand.', 'Terindikasi reupload atau bukan konten milik kreator.',
  ],
  needs_changes: [
    'Tambahkan tag atau mention brand di caption.', 'Tambahkan hashtag wajib campaign.', 'Durasi klip tidak sesuai syarat.', 'Caption tidak sesuai brief.',
  ],
  flagged: ['Views atau engagement mencurigakan, perlu dicek ulang.', 'Postingan tidak bisa diakses publik.'],
};

type Ctx = { refreshCounts: () => void };

export function Submissions({ mode }: { mode: 'review' | 'performance' }) {
  const { refreshCounts } = useOutletContext<Ctx>();
  const [params, setParams] = useSearchParams();
  const tabs = TABS[mode];
  const queue = (tabs.find((t) => t.q === params.get('q'))?.q ?? tabs[0]!.q) as Queue;
  const [search, setSearch] = useState('');
  const [selected, setSelected] = useState<string | null>(params.get('id'));   // ?id= from the brief report
  const [editPresets, setEditPresets] = useState(false);
  const list = useLoad(() => (queue === 'topup' ? Promise.resolve([] as AdminSubmission[]) : listSubmissions(queue, search)), [queue, search]);

  const first = useRef(true);
  useEffect(() => { if (first.current) { first.current = false; return; } setSelected(null); }, [queue, mode]);
  const after = async () => { await list.reload(); refreshCounts(); };

  return (
    <>
      <div className="page-head">
        <div>
          <h1>{mode === 'review' ? 'Submission' : 'Performa & qualified views'}</h1>
          <p className="sub">{mode === 'review'
            ? 'Terima atau tolak klip kreator, lalu bayar klip yang diterima langsung ke rekening kreator. Penolakan wajib punya alasan yang dilihat kreator.'
            : 'Catat raw metrics, lalu tetapkan qualified views. Penghasilan dihitung di server.'}</p>
        </div>
        <div style={{ display: 'flex', gap: 8, alignItems: 'center' }}>
          {mode === 'review' ? <button className="btn secondary" onClick={() => setEditPresets((x) => !x)}>Template alasan</button> : null}
          <input type="search" placeholder="Cari campaign, username, link…" value={search} onChange={(e) => setSearch(e.target.value)} style={{ maxWidth: 280 }} />
        </div>
      </div>
      {mode === 'review' && editPresets ? <PresetsEditor onClose={() => setEditPresets(false)} /> : null}
      <div className="tabs" role="tablist">
        {tabs.map((t) => (
          <button key={t.q} role="tab" aria-selected={queue === t.q} className={`tab ${queue === t.q ? 'on' : ''}`}
            onClick={() => setParams({ q: t.q })}>{t.label}{queue === t.q && list.data && t.q !== 'topup' ? <span className="count">{list.data.length}</span> : null}</button>
        ))}
      </div>
      {queue === 'topup' ? <Topups search={search} onChanged={refreshCounts} /> : <div className="split">
        <div className="list">
          {list.error ? <div className="notice error" style={{ margin: 12 }}>{list.error}</div> : null}
          {list.data && !list.data.length ? <div className="empty">Tidak ada submission di antrian ini.</div> : null}
          {list.data?.map((s) => (
            <button key={s.id} className={`list-item ${selected === s.id ? 'on' : ''}`} onClick={() => setSelected(s.id)}>
              <div className="row"><span className="title">{s.campaign_title}</span><span className={`badge ${STATUS[s.status].tone}`}>{STATUS[s.status].label}</span></div>
              <div className="meta">{s.creator_founding ? <><Founding /> </> : null}@{s.creator_username ?? '—'} · {s.platform} · masuk {ago(s.created_at)}</div>
              {s.check ? <CheckLine c={s.check} req={s.req} caption={s.caption} brand={s.brand_name} /> : null}
              {s.brief ? <div className="meta"><BriefBadge b={s.brief} /></div> : null}
              {s.status === 'completed' ? <div className="meta">Dibayar {idr(s.earned)} · {num(s.qualified_views)} views</div> : null}
              {mode === 'performance' ? <div className="meta">Raw {num(s.views)} · Qualified {num(s.qualified_views)} · metrik {ago(s.last_metrics_at)}</div> : null}
              {mode === 'performance' && s.auto_hold_reason ? <div className="meta" style={{ color: 'var(--warning)' }}>
                {queue === 'held' ? <b>±{idr(heldValue(s))} tertahan · </b> : null}Ditahan: {s.auto_hold_reason}</div> : null}
            </button>
          ))}
        </div>
        <div className="detail">
          {selected ? <Detail key={selected} id={selected} mode={mode} onChanged={after} /> : <div className="empty">Pilih submission dari daftar.</div>}
        </div>
      </div>}
    </>
  );
}

function Detail({ id, mode, onChanged }: { id: string; mode: 'review' | 'performance'; onChanged: () => Promise<void> }) {
  const d = useLoad(async () => {
    const [s, h, checks, log, briefs] = await Promise.all([getSubmission(id), fetchHistory(id), fetchChecks([id]), fetchCheckLog(id), fetchBriefChecks([id])]);
    const [others, reqs] = await Promise.all([fetchCreatorLogs(s.creator_id, id), fetchCaptionReqs([s.campaign_id]).catch(() => ({} as Record<string, CaptionReq>))]);
    return { s, h, req: reqs[s.campaign_id] ?? null, check: checks[id] ?? null, brief: briefs[id] ?? null, log, fair: fairness(log, s.account_followers, typicalEngagement(others)) };
  }, [id]);
  const [shot, setShot] = useState<string | null>(null);
  useEffect(() => {
    setShot(null);
    if (d.data?.s.screenshot_path) proofUrl(d.data.s.screenshot_path).then(setShot).catch(() => setShot(null));
  }, [d.data?.s.screenshot_path]);

  if (d.error) return <div className="notice error">{d.error}</div>;
  if (!d.data) return <div className="sub">Memuat…</div>;
  const { s, h } = d.data;
  const refresh = async () => { await d.reload(); await onChanged(); };
  const trackable = ['approved', 'tracking', 'flagged'].includes(s.status);
  const reviewable = ['pending_review', 'flagged', 'approved', 'tracking'].includes(s.status);

  return (
    <>
      <div className="row" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'flex-start', gap: 12 }}>
        <div>
          <h2>{s.campaign_title}</h2>
          <p className="sub">{s.brand_name} · CPM {idr(s.cpm)} · min {num(s.min_views_to_qualify)} views</p>
        </div>
        <span className={`badge ${STATUS[s.status].tone}`}>{STATUS[s.status].label}</span>
      </div>
      {s.review_reason ? <div className="notice warn" style={{ marginTop: 12 }}>Catatan: {s.review_reason}</div> : null}
      {s.content_state === 'deleted' || s.content_state === 'private'
        ? <div className="notice error" style={{ marginTop: 12 }}>Postingan terdeteksi {s.content_state === 'deleted' ? 'dihapus' : 'diprivat'}.</div> : null}

      <dl className="kv" style={{ marginTop: 16 }}>
        <KV k="Kreator" v={<>{s.creator_name ?? '—'} · @{s.creator_username}{s.creator_founding ? <> <Founding /></> : null}<br /><span className="sub">{s.creator_status} · {s.creator_tier} · {s.creator_approved} disetujui / {s.creator_rejected} ditolak</span></>} />
        <KV k="Akun" v={<>{s.platform} @{s.account_handle ?? '—'}{s.account_followers != null ? <><br /><span className="sub">{num(s.account_followers)} followers</span></> : null}</>} />
        <KV k="Postingan" v={<a href={s.post_url} target="_blank" rel="noreferrer noopener">Buka postingan ↗</a>} />
        <KV k="Tanggal posting (dilaporkan)" v={dt(s.published_at)} />
        <KV k="Disubmit" v={dt(s.created_at)} />
        <KV k="Deadline campaign" v={dt(s.submission_deadline)} />
      </dl>
      {mode === 'review' ? <BriefPanel key={s.id} id={s.id} initial={d.data.brief} /> : null}
      {mode === 'review' ? <CheckPanel id={s.id} initial={d.data.check} log={d.data.log} fair={d.data.fair} req={d.data.req} caption={s.caption} brand={s.brand_name} followers={s.account_followers} onRechecked={d.reload} /> : null}
      {s.caption ? <div className="section"><h3>Caption</h3><p style={{ margin: 0, whiteSpace: 'pre-wrap' }}>{s.caption}</p></div> : null}
      {shot ? <div className="section"><h3>Screenshot</h3><a href={shot} target="_blank" rel="noreferrer noopener"><img src={shot} alt="Screenshot bukti" className="shot" /></a></div> : null}

      {mode === 'review' && ['approved', 'tracking', 'completed'].includes(s.status) ? <PayPanel s={s} latestViews={h.metrics[0]?.views ?? null} fair={d.data.fair} onDone={refresh} /> : null}
      {mode === 'review' && reviewable ? <ReviewPanel s={s} latestViews={h.metrics[0]?.views ?? null} fair={d.data.fair} onDone={refresh} /> : null}
      {['approved', 'tracking', 'completed', 'flagged'].includes(s.status) ? <ForfeitPanel s={s} onDone={refresh} /> : null}
      {mode === 'performance' && trackable ? <MetricsPanel s={s} onDone={refresh} /> : null}
      {mode === 'performance' && s.status === 'tracking' && s.auto_hold_reason ? <div className="notice warn" style={{ marginTop: 16 }}>Ditahan penyaringan otomatis: {s.auto_hold_reason}. Cek klipnya, lalu tetapkan qualified views secara manual di bawah.</div> : null}
      {mode === 'performance' && s.status === 'tracking' ? <QualifyPanel s={s} metrics={h.metrics} onDone={refresh} /> : null}
      {mode === 'performance' && s.status === 'flagged' ? <div className="notice info" style={{ marginTop: 16 }}>Submission ditandai. Selesaikan di halaman Verifikasi (setujui kembali atau tolak) sebelum menghitung qualified views.</div> : null}

      <div className="section">
        <h3>Riwayat raw metrics ({h.metrics.length})</h3>
        {h.metrics.length ? (
          <>
            {signals(h.metrics, s.account_followers).map((x, i) => <div key={i} className={`notice ${x.level === 'warn' ? 'warn' : 'info'}`}>{x.text}</div>)}
            <table>
              <thead><tr><th>Diambil</th><th className="n">Views</th><th className="n">Likes</th><th className="n">Komentar</th><th className="n">Share</th><th className="n">Save</th><th className="n">Engagement</th></tr></thead>
              <tbody>{h.metrics.map((m) => (
                <tr key={m.id}><td>{dt(m.captured_at)}</td><td className="n">{num(m.views)}</td><td className="n">{num(m.likes)}</td><td className="n">{num(m.comments)}</td>
                  <td className="n">{num(m.shares)}</td><td className="n">{num(m.saves)}</td><td className="n">{m.views ? pct((m.likes + m.comments + m.shares) / m.views) : '—'}</td></tr>
              ))}</tbody>
            </table>
          </>
        ) : <p className="sub" style={{ margin: 0 }}>Belum ada metrik.</p>}
      </div>
      {h.snapshots.length ? (
        <div className="section">
          <h3>Riwayat qualified views</h3>
          <table>
            <thead><tr><th>Waktu</th><th className="n">Raw</th><th className="n">Qualified</th><th className="n">Sebelumnya</th><th>Catatan</th></tr></thead>
            <tbody>{h.snapshots.map((x) => (
              <tr key={x.id}><td>{dt(x.created_at)}</td><td className="n">{num(x.raw_views)}</td><td className="n">{num(x.qualified_views)}</td>
                <td className="n">{num(x.previous_qualified_views)}</td><td>{x.computed_by ? '' : <span className="badge" style={{ marginRight: 6 }}>Otomatis</span>}{x.budget_capped ? 'Dibatasi budget. ' : ''}{x.note ?? ''}</td></tr>
            ))}</tbody>
          </table>
        </div>
      ) : null}
    </>
  );
}

function KV({ k, v }: { k: string; v: ReactNode }) { return <div><dt>{k}</dt><dd>{v}</dd></div>; }

const CHECK: Record<SubmissionCheck['status'], { label: string; tone: string }> = {
  ok: { label: 'Akun cocok', tone: 'success' }, not_owner: { label: 'Bukan akun kreator', tone: 'danger' },
  not_found: { label: 'Postingan tidak ditemukan', tone: 'danger' }, unreadable: { label: 'Cek manual', tone: 'warning' },
};
function CheckLine({ c, req, caption, brand }: { c: SubmissionCheck; req?: CaptionReq | null; caption?: string | null; brand?: string | null }) {
  const caps = captionChecks(req, c, caption, [brand ?? null]);
  const lr = likeRate(c);
  return (
    <>
      <div className="meta"><span className={`badge ${CHECK[c.status].tone}`}>{CHECK[c.status].label}</span>{c.views != null ? ` · ${num(c.views)} views` : ''}
        {lr != null ? ` · like rate ${pct(lr)}` : ''}
        {c.posted_before_join ? <> · <span className="badge danger">Diposting sebelum bergabung</span></> : null}</div>
      {caps.length ? <div className="meta"><CapChips caps={caps} /></div> : null}
    </>
  );
}
// Required caption tags: green when found, red when missing, grey when the caption could not be read.
function CapChips({ caps }: { caps: { label: string; ok: boolean | null }[] }) {
  return (
    <span style={{ display: 'inline-flex', gap: 6, flexWrap: 'wrap' }}>
      {caps.map((k) => (
        <span key={k.label} className={`badge ${k.ok == null ? '' : k.ok ? 'success' : 'danger'}`} title={k.ok == null ? 'Caption belum terbaca' : k.ok ? 'Ada di caption' : 'Tidak ada di caption'}>
          {k.ok == null ? '?' : k.ok ? '✓' : '✗'} {k.label}
        </span>
      ))}
    </span>
  );
}
// Result of the automatic check made when the creator submitted the link, the views history the checks
// recorded since (every 6 hours), and the fairness score built from it. A re-check adds a point now.
function CheckPanel({ id, initial, log, fair, req, caption, brand, followers, onRechecked }: { id: string; initial: SubmissionCheck | null; log: CheckPoint[]; fair: Fairness;
  req: CaptionReq | null; caption: string | null; brand: string | null; followers: number | null; onRechecked: () => Promise<void> }) {
  const [c, setC] = useState(initial);
  const [busy, setBusy] = useState(false);
  const again = async () => { setBusy(true); const r = await runCheck(id); if (r) { setC(r); await onRechecked(); } setBusy(false); };
  const pts = log.filter((p) => p.views != null);
  return (
    <div className="section">
      <h3>Cek otomatis &amp; kewajaran views</h3>
      {c ? (
        <>
          <div style={{ display: 'flex', gap: 8, alignItems: 'center', flexWrap: 'wrap' }}>
            <span className={`badge ${CHECK[c.status].tone}`}>{CHECK[c.status].label}</span>
            {c.author ? <span>@{c.author}</span> : null}
            {c.views != null ? <span>· {num(c.views)} views</span> : null}
            {c.likes != null ? <span>· {num(c.likes)} likes</span> : null}
            <span className="sub">· dicek {ago(c.checked_at)}</span>
          </div>
          {c.note ? <p className="sub" style={{ margin: '6px 0 0' }}>{c.note}</p> : null}
          {c.posted_at ? <p className="sub" style={{ margin: '6px 0 0' }}>Diposting di platform: {dt(c.posted_at)}</p> : null}
          {c.posted_before_join ? <div className="notice error" style={{ marginTop: 8 }}>Tanggal asli postingan lebih awal dari waktu kreator bergabung ke campaign. Video lama tidak boleh dihitung.</div> : null}
          <BotData c={c} req={req} caption={caption} brand={brand} followers={followers} />
        </>
      ) : <p className="sub" style={{ margin: 0 }}>Belum dicek.</p>}
      <FairBox fair={fair} />
      {pts.length > 1 ? (
        <table style={{ marginTop: 10 }}>
          <thead><tr><th>Dicek</th><th className="n">Views</th><th className="n">Likes</th><th className="n">Komentar</th><th className="n">Engagement</th></tr></thead>
          <tbody>{pts.slice().reverse().slice(0, 12).map((p, i) => (
            <tr key={i}><td>{dt(p.checked_at)}</td><td className="n">{num(p.views!)}</td><td className="n">{p.likes != null ? num(p.likes) : '—'}</td>
              <td className="n">{p.comments != null ? num(p.comments) : '—'}</td><td className="n">{p.views && p.likes != null ? pct(((p.likes ?? 0) + (p.comments ?? 0) + (p.shares ?? 0)) / p.views) : '—'}</td></tr>
          ))}</tbody>
        </table>
      ) : null}
      <button className="btn secondary" style={{ marginTop: 10 }} onClick={again} disabled={busy}>{busy ? 'Mengecek…' : c ? 'Cek ulang' : 'Cek sekarang'}</button>
    </div>
  );
}

// Everything else the check read from the public post page (0100), with what it suggests for review.
const mmss = (n: number) => `${Math.floor(n / 60)}:${String(n % 60).padStart(2, '0')}`;
function BotData({ c, req, caption, brand, followers }: { c: SubmissionCheck; req: CaptionReq | null; caption: string | null; brand: string | null; followers: number | null }) {
  const x: CheckDetails = c.details ?? {};
  const v = c.views;
  const hours = c.posted_at ? Math.max(1, (Date.parse(c.checked_at) - Date.parse(c.posted_at)) / 36e5) : null;
  const inter = (c.likes ?? 0) + (c.comments ?? 0) + (c.shares ?? 0) + (x.saves ?? 0);
  const eng = v && c.likes != null ? inter / v : null;
  const fol = x.author_followers ?? followers;
  const caps = captionChecks(req, c, caption, [brand]);
  const lr = likeRate(c);
  const tiles: [string, ReactNode][] = [];
  if (v != null && hours) tiles.push(['Views / jam', `${num(Math.round(v / hours))} · ${hours < 48 ? `${Math.round(hours)} jam` : `${Math.round(hours / 24)} hari`} sejak posting`]);
  if (lr != null) tiles.push(['Like rate', `${pct(lr)} · ${num(c.likes!)} likes / ${num(c.views!)} views`]);
  if (eng != null) tiles.push(['Engagement', pct(eng)]);
  if (c.likes != null) tiles.push(['Likes', num(c.likes)]);
  if (c.comments != null) tiles.push(['Komentar', num(c.comments)]);
  if (c.shares != null) tiles.push(['Share', num(c.shares)]);
  if (x.saves != null) tiles.push(['Save', num(x.saves)]);
  if (x.duration_s != null) tiles.push(['Durasi', mmss(x.duration_s)]);
  if (x.music) tiles.push(['Audio', <>{x.music}{x.music_original != null ? <span className="sub"> · {x.music_original ? 'suara asli' : 'audio orang lain'}</span> : null}</>]);
  if (fol != null) tiles.push(['Followers akun', num(fol)]);
  if (x.subscribers) tiles.push(['Subscriber', x.subscribers]);
  if (x.author_videos != null) tiles.push(['Total video akun', num(x.author_videos)]);
  if (x.author_likes != null) tiles.push(['Total likes akun', num(x.author_likes)]);
  if (x.author_name) tiles.push(['Nama akun', <>{x.author_name}{x.author_verified ? <span className="sub"> · centang biru</span> : null}</>]);
  if (x.region) tiles.push(['Lokasi dibuat', x.region]);
  const warn: string[] = [];
  if (x.is_ad) warn.push('Ditandai sebagai iklan berbayar oleh platform: views bisa dari promosi, bukan organik.');
  if (x.region && x.region !== 'ID') warn.push(`Video dibuat dari luar Indonesia (${x.region}).`);
  const miss = caps.filter((k) => k.ok === false).map((k) => k.label);
  if (miss.length) warn.push(`Caption belum memuat ${miss.join(' dan ')}. Wajib sesuai syarat campaign.`);
  if (x.duration_s != null && x.duration_s < 7) warn.push(`Video sangat pendek (${x.duration_s} detik).`);
  if (eng != null && v != null && v >= 10_000 && eng < 0.005) warn.push(`Engagement ${pct(eng)} sangat rendah untuk ${num(v)} views: cek kemungkinan views bot.`);
  if (x.author_videos != null && x.author_videos <= 3) warn.push(`Akun baru: hanya ${x.author_videos} video.`);
  if (!tiles.length && !x.caption && !x.title && !caps.length) return null;
  return (
    <div style={{ marginTop: 12 }}>
      {warn.map((w, i) => <div key={i} className="notice warn" style={{ marginTop: i ? 6 : 0 }}>{w}</div>)}
      {caps.length ? <div style={{ marginTop: warn.length ? 8 : 0 }}><CapChips caps={caps} /></div> : null}
      {tiles.length ? <dl className="kv" style={{ marginTop: 10 }}>{tiles.map(([k, val]) => <KV key={k} k={k} v={val} />)}</dl> : null}
      {x.title ? <p style={{ margin: '10px 0 0' }}><b>{x.title}</b></p> : null}
      {x.caption ? <p className="sub" style={{ margin: '8px 0 0', whiteSpace: 'pre-wrap' }}>{x.caption}</p> : null}
    </div>
  );
}

function FairBox({ fair }: { fair: Fairness }) {
  return (
    <div className={`notice ${fair.tone === 'danger' ? 'error' : fair.tone === 'warning' ? 'warn' : 'info'}`} style={{ marginTop: 10 }}>
      <b>Skor kewajaran: {fair.label === 'Belum cukup data' ? fair.label : `${fair.score}/100 · ${fair.label}`}</b>
      <ul style={{ margin: '6px 0 0', paddingLeft: 18 }}>{fair.reasons.map((r, i) => <li key={i}>{r}</li>)}</ul>
    </div>
  );
}

// Template alasan (0079): one reason per line for each decision; buttons in the review panel fill the reason.
const PRESET_GROUPS: { k: keyof ReviewPresets; label: string }[] = [
  { k: 'rejected', label: 'Tolak' }, { k: 'needs_changes', label: 'Minta revisi' }, { k: 'flagged', label: 'Tandai' }];
function PresetsEditor({ onClose }: { onClose: () => void }) {
  const db = useLoad(getReviewPresets, []);
  const [text, setText] = useState<Record<string, string> | null>(null);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<{ tone: 'error' | 'success'; text: string } | null>(null);
  const value = (k: keyof ReviewPresets) => text?.[k] ?? (db.data?.[k] ?? PRESETS[k as SubStatus] ?? []).join('\n');
  async function save() {
    setBusy(true); setMsg(null);
    const lines = (k: keyof ReviewPresets) => value(k).split('\n').map((x) => x.trim()).filter(Boolean);
    try { await setReviewPresets({ rejected: lines('rejected'), needs_changes: lines('needs_changes'), flagged: lines('flagged') });
      setMsg({ tone: 'success', text: 'Template tersimpan.' }); await db.reload(); setText(null); }
    catch (e) { setMsg({ tone: 'error', text: adminError(e) }); } finally { setBusy(false); }
  }
  return (
    <div className="card section" style={{ display: 'grid', gap: 12 }}>
      <h3 style={{ margin: 0 }}>Template alasan</h3>
      <p className="sub" style={{ margin: 0 }}>Satu alasan per baris (maks 20 per jenis). Muncul sebagai tombol cepat saat review; kreator melihat alasan yang dipilih.</p>
      <div className="grid3">
        {PRESET_GROUPS.map((g) => (
          <label key={g.k} className="field">{g.label}
            <textarea rows={7} value={value(g.k)} onChange={(e) => setText((t) => ({ ...(t ?? {}), [g.k]: e.target.value }))} />
          </label>
        ))}
      </div>
      {msg ? <div className={`notice ${msg.tone === 'error' ? 'error' : 'info'}`}>{msg.text}</div> : null}
      <div className="actions">
        <button className="btn" onClick={save} disabled={busy || !db.data}>{busy ? 'Menyimpan…' : 'Simpan template'}</button>
        <button className="btn secondary" onClick={onClose}>Tutup</button>
      </div>
    </div>
  );
}

function ReviewPanel({ s, latestViews, fair, onDone }: { s: AdminSubmission; latestViews: number | null; fair: Fairness; onDone: () => Promise<void> }) {
  const options: { d: SubStatus; label: string; cls: string }[] = s.status === 'approved' || s.status === 'tracking'
    ? [{ d: 'flagged', label: 'Tandai', cls: 'warn' }, { d: 'rejected', label: 'Tolak', cls: 'danger' }]
    : [
        { d: 'approved', label: 'Setujui', cls: '' }, { d: 'needs_changes', label: 'Minta revisi', cls: 'secondary' },
        { d: 'rejected', label: 'Tolak', cls: 'danger' }, ...(s.status === 'pending_review' ? [{ d: 'flagged' as SubStatus, label: 'Tandai', cls: 'warn' }] : []),
      ];
  const [decision, setDecision] = useState<SubStatus | null>(null);
  const [reason, setReason] = useState('');
  const db = useLoad(getReviewPresets, []);
  const presets = (d: SubStatus) => (db.data?.[d as keyof ReviewPresets]?.length ? db.data[d as keyof ReviewPresets] : PRESETS[d]) ?? null;
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const needsReason = decision && decision !== 'approved';

  // Approving credits the views in the same step (0049), so the campaign budget is cut right away.
  // Other decisions are explained to the creator, so they ask for a reason.

  async function confirm() {
    if (!decision) return;
    if (needsReason && !reason.trim()) return setError('Alasan wajib diisi — kreator akan melihatnya.');
    setBusy(true); setError(null);
    try { await reviewSubmission(s.id, decision, needsReason ? reason.trim() : null); setDecision(null); setReason(''); await onDone(); }
    catch (e) { setError(adminError(e)); }
    finally { setBusy(false); }
  }

  return (
    <div className="section card">
      <h2>Keputusan review</h2>
      <div className="actions">
        {options.map((o) => (
          <button key={o.d} className={`btn ${o.cls}`} aria-pressed={decision === o.d} style={decision === o.d ? { outline: '2px solid var(--blue)' } : undefined}
            onClick={() => { setDecision(o.d); setError(null); }} disabled={busy}>{o.label}</button>
        ))}
      </div>
      {decision && presets(decision)?.length ? (
        <div className="presets">{presets(decision)!.map((p) => <button key={p} className="preset" onClick={() => setReason(p)}>{p}</button>)}</div>
      ) : null}
      {needsReason ? <label className="field">Alasan (dilihat kreator)<textarea value={reason} onChange={(e) => setReason(e.target.value)} /></label> : null}
      {error ? <div className="notice error">{error}</div> : null}
      {decision === 'approved' ? <PayPanel s={s} latestViews={latestViews} fair={fair} onDone={onDone} approve onCancel={() => setDecision(null)} /> : null}
      {decision && decision !== 'approved' ? (
        <div className="actions">
          <button className="btn" onClick={confirm} disabled={busy}>{busy ? 'Menyimpan…' : `Konfirmasi: ${STATUS[decision].label}`}</button>
          <button className="btn secondary" onClick={() => setDecision(null)}>Batal</button>
        </div>
      ) : null}
    </div>
  );
}

// Cheating clip → only this clip is forfeited (0074): unpaid earnings cancelled, anything withdrawn taken back
// from the next withdrawal, budget back to the campaign, creator told why. The account stays active.
function ForfeitPanel({ s, onDone }: { s: AdminSubmission; onDone: () => Promise<void> }) {
  const [open, setOpen] = useState(false);
  const [reason, setReason] = useState('views tidak wajar (terindikasi bot)');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  async function go() {
    if (!reason.trim()) return setError('Alasan wajib diisi — kreator akan melihatnya.');
    setBusy(true); setError(null);
    try { await forfeitSubmission(s.id, reason.trim()); setOpen(false); await onDone(); }
    catch (e) { setError(adminError(e)); }
    finally { setBusy(false); }
  }
  if (!open) return <div className="actions" style={{ marginTop: 12 }}><button className="btn danger secondary" onClick={() => setOpen(true)}>Hanguskan klip (curang)</button></div>;
  return (
    <div className="section card">
      <h2>Hanguskan klip</h2>
      <p className="sub" style={{ marginTop: 0 }}>Hanya klip ini: views & penghasilannya jadi 0 ({idr(s.earned)}), budget kembali ke campaign.
        Yang sudah dicairkan dipotong dari pencairan berikutnya. Akun kreator tetap aktif.</p>
      <div className="presets">{['views tidak wajar (terindikasi bot)', 'likes/komentar palsu', 'bukan konten milik kreator'].map((p) =>
        <button key={p} className="preset" onClick={() => setReason(p)}>{p}</button>)}</div>
      <label className="field">Alasan (dilihat kreator)<textarea value={reason} onChange={(e) => setReason(e.target.value)} /></label>
      {error ? <div className="notice error">{error}</div> : null}
      <div className="actions">
        <button className="btn danger" onClick={go} disabled={busy}>{busy ? 'Menyimpan…' : 'Konfirmasi hanguskan'}</button>
        <button className="btn secondary" onClick={() => setOpen(false)} disabled={busy}>Batal</button>
      </div>
    </div>
  );
}

// Accepted clip → pay it: views in, amount computed (CPM, minimum, cap, budget), level fee off, transferred by hand.
function PayPanel({ s, latestViews, fair, onDone, approve = false, onCancel }: { s: AdminSubmission; latestViews: number | null; fair: Fairness; onDone: () => Promise<void>; approve?: boolean; onCancel?: () => void }) {
  const [views, setViews] = useState(String(Math.max(latestViews ?? 0, s.qualified_views) || ''));
  // Read the post's public view count once and prefill it; the admin still checks it before crediting.
  const [auto, setAuto] = useState<PublicViews | 'loading' | null>(null);
  const readAuto = async () => {
    setAuto('loading');
    const r = await readPublicViews(s.id);
    setAuto(r);
    if ('views' in r && r.views >= s.qualified_views) setViews(String(r.views));
  };
  useEffect(() => { void readAuto(); }, [s.id]);   // eslint-disable-line react-hooks/exhaustive-deps
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [ok, setOk] = useState<string | null>(null);
  const v = Number(views.replace(/[.,\s]/g, ''));
  const valid = /^\d+$/.test(views.replace(/[.,\s]/g, ''));
  const p = useMemo(() => previewEarnings({
    qualified: valid ? v : 0, minViews: s.min_views_to_qualify, cpm: s.cpm, maxPerSubmission: s.max_earning_per_submission,
    alreadyEarned: s.earned, budget: s.budget, campaignEarned: s.campaign_earned, override: s.budget_override,
  }), [v, valid, s]);
  const amount = Math.max(p.delta, 0);
  const share = s.creator_share_pct ?? 100;
  const gross = share > 0 ? Math.round((amount * 100) / share) : amount;

  async function credit() {
    setError(null); setOk(null);
    if (!valid) return setError('Isi angka views.');
    if (v < s.qualified_views) return setError(`Views tidak boleh lebih kecil dari yang sudah dihitung (${num(s.qualified_views)}).`);
    setBusy(true);
    try {
      if (approve) await approveSubmission(s.id, v, null); else await creditSubmission(s.id, v, null);
      setOk(`${approve ? 'Disetujui. ' : ''}${idr(amount)} masuk ke saldo kreator dan langsung terpotong dari budget campaign.`); await onDone();
    }
    catch (e) { setError(adminError(e)); }
    finally { setBusy(false); }
  }
  return (
    <div className="section card">
      <h2>{approve ? 'Setujui & masukkan ke saldo' : s.status === 'completed' ? 'Sudah masuk saldo' : 'Masukkan ke saldo kreator'}</h2>
      {fair.tone === 'danger' || fair.tone === 'warning' ? <FairBox fair={fair} /> : null}
      {s.status === 'completed' ? <p className="sub" style={{ margin: 0 }}>Sudah dihitung {num(s.qualified_views)} views ({idr(s.earned)}). Views naik lagi? Isi views terbaru untuk menambah selisihnya.</p> : null}
      <p className="sub" style={{ margin: 0 }}>Cek views di <a href={s.post_url} target="_blank" rel="noreferrer noopener">postingan ↗</a>. Tarif kreator {idr(s.cpm)} per 1.000 views, minimal {num(s.min_views_to_qualify)} views{s.max_earning_per_submission ? `, maks ${idr(s.max_earning_per_submission)} per klip` : ''}.</p>
      <label className="field">Views<input inputMode="numeric" value={views} onChange={(e) => setViews(e.target.value)} />
        <span className="sub" style={{ fontWeight: 400 }}>
          {auto === 'loading' ? 'Membaca views dari postingan…'
            : auto && 'views' in auto ? <>Terbaca otomatis: {num(auto.views)} views{auto.likes != null ? ` · ${num(auto.likes)} likes` : ''}. <a href="#" onClick={(e) => { e.preventDefault(); void readAuto(); }}>Baca ulang</a></>
            : auto ? <>Views tidak terbaca otomatis, isi manual dari postingan. <a href="#" onClick={(e) => { e.preventDefault(); void readAuto(); }}>Coba lagi</a></> : null}
        </span></label>
      <div className="preview">
        {share < 100 && amount > 0 ? (
          <dl className="kv" style={{ gridTemplateColumns: 'repeat(3, minmax(0, 1fr))' }}>
            <div><dt>Nilai views</dt><dd>{idr(gross)}</dd></div>
            <div><dt>Fee platform kreator ({num(100 - share)}%)</dt><dd>−{idr(gross - amount)}</dd></div>
            <div><dt>Bersih ke kreator</dt><dd>{idr(amount)}</dd></div>
          </dl>
        ) : null}
        <span>Masuk ke saldo kreator (bersih)</span>
        <strong>{idr(amount)}</strong>
        <span className="sub">Fee platform {num(100 - share)}% sudah dipotong. Saat tarik saldo hanya ada biaya transfer + bonus level.</span>
        {p.belowMin ? <span style={{ color: 'var(--warning)' }}>Di bawah minimum {num(s.min_views_to_qualify)} views, jadi bayarannya 0.</span> : null}
        {p.capped ? <span style={{ color: 'var(--warning)' }}>Dibatasi sisa budget campaign.</span> : null}
        <span className="sub">Sisa budget kreator di campaign: {idr(Math.max(s.budget - s.campaign_earned, 0))} → {idr(Math.max(s.budget - s.campaign_earned - amount, 0))}</span>
      </div>
      {error ? <div className="notice error">{error}</div> : null}
      {ok ? <div className="notice ok">{ok}</div> : null}
      <div className="actions">
        <button className="btn" onClick={credit} disabled={busy || !valid || (!approve && amount <= 0)}>
          {busy ? 'Menyimpan…' : approve ? `Setujui & masukkan ${idr(amount)}` : `Masukkan ${idr(amount)} ke saldo`}</button>
        {onCancel ? <button className="btn secondary" onClick={onCancel} disabled={busy}>Batal</button> : null}
      </div>
    </div>
  );
}

function MetricsPanel({ s, onDone }: { s: AdminSubmission; onDone: () => Promise<void> }) {
  const [f, setF] = useState({ views: '', likes: '', comments: '', shares: '', saves: '', capturedAt: toLocalInput(), state: 'live' });
  const [toReport, setToReport] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [ok, setOk] = useState<string | null>(null);
  const toInt = (v: string) => (v.trim() === '' ? 0 : Number(v.replace(/[.,\s]/g, '')));
  const bad = ['views', 'likes', 'comments', 'shares', 'saves'].some((k) => !/^\d*$/.test(f[k as 'views'].replace(/[.,\s]/g, '')));

  async function save() {
    setError(null); setOk(null);
    if (!f.views.trim()) return setError('Views wajib diisi.');
    if (bad) return setError('Isi angka saja.');
    setBusy(true);
    try {
      const views = toInt(f.views);
      const m = await recordMetrics(s.id, { views, likes: toInt(f.likes), comments: toInt(f.comments), shares: toInt(f.shares), saves: toInt(f.saves),
        capturedAt: new Date(f.capturedAt).toISOString(), state: f.state });
      // One step to the brand report: count these views as qualified right away (raw = qualified). Lower than what
      // is already counted means earnings would drop — that stays a deliberate decision in the form below.
      if (toReport && f.state === 'live' && s.status !== 'flagged' && views >= s.qualified_views) {
        await qualifyViews(s.id, m.id, views, 'Input manual', false);
        setOk(`${num(views)} views masuk ke laporan brand. Penghasilan kreator diperbarui.`);
      } else if (toReport && f.state === 'live' && views < s.qualified_views) {
        setOk(`Metrik tersimpan. Views lebih kecil dari yang sudah dihitung (${num(s.qualified_views)}), jadi atur qualified views di bawah.`);
      } else {
        setOk(f.state === 'live' ? 'Metrik tersimpan.' : 'Metrik tersimpan. Submission otomatis ditandai karena postingan tidak publik.');
      }
      setF({ ...f, views: '', likes: '', comments: '', shares: '', saves: '', capturedAt: toLocalInput() });
      await onDone();
    } catch (e) { setError(adminError(e)); }
    finally { setBusy(false); }
  }
  const input = (k: keyof typeof f, label: string) => (
    <label className="field">{label}<input inputMode="numeric" value={f[k]} onChange={(e) => setF({ ...f, [k]: e.target.value })} /></label>
  );
  return (
    <div className="section card">
      <h2>Isi views</h2>
      <p className="sub" style={{ margin: 0 }}>Salin angka dari postingan <a href={s.post_url} target="_blank" rel="noreferrer noopener">↗</a>. Data mentah tidak pernah ditimpa; setiap input jadi snapshot baru.</p>
      <div className="grid3">{input('views', 'Views *')}{input('likes', 'Likes')}{input('comments', 'Komentar')}{input('shares', 'Share')}{input('saves', 'Save')}
        <label className="field">Diambil pada<input type="datetime-local" value={f.capturedAt} max={toLocalInput()} onChange={(e) => setF({ ...f, capturedAt: e.target.value })} /></label>
      </div>
      <label className="field">Status postingan
        <select value={f.state} onChange={(e) => setF({ ...f, state: e.target.value })}>
          <option value="live">Publik</option><option value="private">Diprivat</option><option value="deleted">Dihapus</option><option value="unknown">Tidak bisa dicek</option>
        </select>
      </label>
      {f.state === 'live' && s.status !== 'flagged' ? (
        <label className="check"><input type="checkbox" checked={toReport} onChange={(e) => setToReport(e.target.checked)} />Langsung masukkan ke laporan brand (semua views dihitung qualified)</label>
      ) : null}
      {error ? <div className="notice error">{error}</div> : null}
      {ok ? <div className="notice ok">{ok}</div> : null}
      <div className="actions"><button className="btn" onClick={save} disabled={busy}>{busy ? 'Menyimpan…' : toReport && f.state === 'live' && s.status !== 'flagged' ? 'Simpan & masukkan ke laporan' : 'Simpan metrik'}</button></div>
    </div>
  );
}

function QualifyPanel({ s, metrics, onDone }: { s: AdminSubmission; metrics: { id: string; views: number; captured_at: string }[]; onDone: () => Promise<void> }) {
  const [metricId, setMetricId] = useState(metrics[0]?.id ?? '');
  const metric = metrics.find((m) => m.id === metricId);
  const [qualified, setQualified] = useState(String(metrics[0]?.views ?? s.qualified_views));
  const [note, setNote] = useState('');
  const [allowDecrease, setAllowDecrease] = useState(false);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [ok, setOk] = useState<string | null>(null);

  const q = Number(qualified.replace(/[.,\s]/g, ''));
  const valid = /^\d+$/.test(qualified.replace(/[.,\s]/g, ''));
  const decreasing = valid && q < s.qualified_views;
  const p = useMemo(() => previewEarnings({
    qualified: valid ? q : 0, minViews: s.min_views_to_qualify, cpm: s.cpm, maxPerSubmission: s.max_earning_per_submission,
    alreadyEarned: s.earned, budget: s.budget, campaignEarned: s.campaign_earned, override: s.budget_override,
  }), [q, valid, s]);

  if (!metrics.length) return null;
  async function save() {
    setError(null); setOk(null);
    if (!valid) return setError('Isi angka qualified views.');
    if (metric && q > metric.views) return setError('Qualified views melebihi raw views snapshot ini.');
    if (decreasing && (!allowDecrease || !note.trim())) return setError('Penurunan butuh centang "izinkan penurunan" dan alasan.');
    setBusy(true);
    try { await qualifyViews(s.id, metricId, q, note.trim() || null, allowDecrease); setOk('Qualified views disimpan dan penghasilan diperbarui.'); setNote(''); setAllowDecrease(false); await onDone(); }
    catch (e) { setError(adminError(e)); }
    finally { setBusy(false); }
  }
  return (
    <div className="section card">
      <h2>Tetapkan qualified views</h2>
      <div className="grid2">
        <label className="field">Snapshot metrik
          <select value={metricId} onChange={(e) => { setMetricId(e.target.value); const m = metrics.find((x) => x.id === e.target.value); if (m) setQualified(String(m.views)); }}>
            {metrics.map((m) => <option key={m.id} value={m.id}>{dt(m.captured_at)} — {num(m.views)} views</option>)}
          </select>
        </label>
        <label className="field">Qualified views<input inputMode="numeric" value={qualified} onChange={(e) => setQualified(e.target.value)} /></label>
      </div>
      <p className="sub" style={{ margin: 0 }}>Kurangi views dari bot, promosi berbayar, atau lonjakan tidak wajar. Saat ini: {num(s.qualified_views)} qualified, {idr(s.earned)} dibayarkan ke kreator.</p>
      <div className="preview">
        <span>Perubahan penghasilan (perkiraan)</span>
        <strong style={{ color: p.delta < 0 ? 'var(--danger)' : undefined }}>{p.delta >= 0 ? '+' : '−'}{idr(Math.abs(p.delta))}</strong>
        <span className="sub">Total untuk klip ini: {idr(s.earned + p.delta)} · Sisa budget campaign: {idr(Math.max(s.budget - s.campaign_earned, 0))}{s.budget_override ? ' (override aktif)' : ''}</span>
        {p.belowMin ? <span style={{ color: 'var(--warning)' }}>Di bawah minimum {num(s.min_views_to_qualify)} views — penghasilan 0.</span> : null}
        {p.capped ? <span style={{ color: 'var(--warning)' }}>Dibatasi sisa budget. Campaign akan berpindah ke status "Segera berakhir".</span> : null}
        {s.max_earning_per_submission && p.target >= s.max_earning_per_submission ? <span style={{ color: 'var(--warning)' }}>Mencapai batas {idr(s.max_earning_per_submission)} per klip.</span> : null}
      </div>
      {decreasing ? <label className="check"><input type="checkbox" checked={allowDecrease} onChange={(e) => setAllowDecrease(e.target.checked)} />Izinkan penurunan (penghasilan kreator akan dikurangi)</label> : null}
      <label className="field">Catatan {decreasing ? '(wajib)' : '(opsional, tercatat di audit log)'}<textarea value={note} onChange={(e) => setNote(e.target.value)} /></label>
      {error ? <div className="notice error">{error}</div> : null}
      {ok ? <div className="notice ok">{ok}</div> : null}
      <div className="actions"><button className="btn" onClick={save} disabled={busy || !valid}>{busy ? 'Menyimpan…' : 'Simpan qualified views'}</button></div>
    </div>
  );
}

// "Views naik" (0102): paid clips whose views kept growing. Auto top-ups sit in the creator's balance as held until
// approved here; growth the fraud filters held back is shown with the reason and credited at the latest views on approval.
function Topups({ search, onChanged }: { search: string; onChanged: () => void }) {
  const d = useLoad(fetchTopups, []);
  const [pick, setPick] = useState<Set<string>>(new Set());
  const [reason, setReason] = useState('');
  const [rejecting, setRejecting] = useState(false);
  const [busy, setBusy] = useState(false);
  const [err, setErr] = useState<string | null>(null);
  const q = search.trim().toLowerCase();
  const rows = (d.data ?? []).filter((t) => !q || [t.campaign_title, t.creator_username, t.post_url].some((x) => x?.toLowerCase().includes(q)));
  const toggle = (id: string) => setPick((p) => { const n = new Set(p); if (n.has(id)) n.delete(id); else n.add(id); return n; });
  const clean = rows.filter((t) => !t.hold_reason).map((t) => t.submission_id);
  const ids = [...pick].filter((id) => rows.some((t) => t.submission_id === id));
  const total = rows.filter((t) => pick.has(t.submission_id)).reduce((a, t) => a + t.pending_amount + t.held_amount, 0);
  const go = async (approve: boolean) => {
    setBusy(true); setErr(null);
    try { await decideTopups(ids, approve, approve ? null : reason.trim()); setPick(new Set()); setReason(''); setRejecting(false); await d.reload(); onChanged(); }
    catch (e) { setErr(adminError(e)); } finally { setBusy(false); }
  };
  return (
    <div className="card" style={{ padding: 16 }}>
      <p className="sub" style={{ marginTop: 0 }}>Klip yang sudah dibayar tapi views-nya terus naik. Tambahan yang lolos pengecekan otomatis sudah masuk saldo kreator sebagai <b>tertahan</b> dan memotong budget; baru bisa ditarik setelah kamu setujui. Yang <b>ditahan filter</b> belum dihitung sama sekali.</p>
      {d.error ? <div className="notice error">{d.error}</div> : null}
      {err ? <div className="notice error">{err}</div> : null}
      {d.data && !rows.length ? <div className="empty">Belum ada tambahan views yang perlu dicek.</div> : null}
      {rows.length ? (
        <div style={{ display: 'flex', gap: 8, flexWrap: 'wrap', alignItems: 'center', margin: '12px 0' }}>
          <button className="btn secondary" onClick={() => setPick(new Set(clean))} disabled={!clean.length}>Pilih semua yang lolos ({clean.length})</button>
          <button className="btn secondary" onClick={() => setPick(new Set())} disabled={!ids.length}>Kosongkan</button>
          <span className="sub" style={{ marginLeft: 'auto' }}>{ids.length} dipilih · {idr(total)}</span>
          <button className="btn" disabled={!ids.length || busy} onClick={() => go(true)}>Setujui</button>
          <button className="btn danger" disabled={!ids.length || busy} onClick={() => setRejecting((x) => !x)}>Tolak</button>
        </div>
      ) : null}
      {rejecting ? (
        <div style={{ display: 'flex', gap: 8, marginBottom: 12 }}>
          <input placeholder="Alasan (dilihat kreator), mis. views terindikasi bot" value={reason} onChange={(e) => setReason(e.target.value)} style={{ flex: 1 }} />
          <button className="btn danger" disabled={!reason.trim() || busy} onClick={() => go(false)}>Tolak {ids.length} klip</button>
        </div>
      ) : null}
      <div className="table-wrap">
        <table className="table">
          <thead><tr><th></th><th>Kreator · campaign</th><th>Dibayar</th><th>Views terbaru</th><th>Tambahan</th><th>Status</th></tr></thead>
          <tbody>
            {rows.map((t) => {
              const add = t.hold_reason ? t.held_amount : t.pending_amount;
              const addViews = t.hold_reason ? Math.max(0, (t.latest_views ?? 0) - t.paid_views - t.pending_views) : t.pending_views;
              return (
                <tr key={t.submission_id}>
                  <td><input type="checkbox" checked={pick.has(t.submission_id)} onChange={() => toggle(t.submission_id)} /></td>
                  <td>{t.creator_founding ? <><Founding /> </> : null}@{t.creator_username ?? '—'}<div className="sub">{t.campaign_title} · {t.platform} · <a href={t.post_url} target="_blank" rel="noreferrer">buka</a></div></td>
                  <td>{num(t.paid_views)} views<div className="sub">{idr(t.paid_amount)}</div></td>
                  <td>{t.latest_views == null ? '—' : num(t.latest_views)}<div className="sub">dicek {ago(t.last_metrics_at)}</div></td>
                  <td><b>+{idr(add)}</b><div className="sub">+{num(addViews)} views</div></td>
                  <td>{t.hold_reason ? <span className="badge warning">Ditahan: {t.hold_reason}</span> : <span className="badge blue">Lolos cek · tertahan {ago(t.pending_since)}</span>}</td>
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>
    </div>
  );
}
