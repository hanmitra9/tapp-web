import { useEffect, useState } from 'react';
import { listBioReviews, listLinkedAccounts, reviewBio, unverifyPlatform, type AccountFilter, type BioReview, type LinkedAccount } from '../lib/api';
import { Founding } from '../lib/founding';
import { adminError } from '../lib/errors';
import { ago, dt, num } from '../lib/format';
import { useLoad } from '../lib/useLoad';

const TABS: { f: AccountFilter; label: string }[] = [
  { f: 'verified', label: 'Terverifikasi' }, { f: 'pending', label: 'Belum verifikasi' }, { f: 'all', label: 'Semua' },
];
const PLATFORM: Record<string, string> = { tiktok: 'TikTok', youtube: 'YouTube', instagram: 'Instagram', x: 'X', facebook: 'Facebook' };
const BIO: Record<string, string> = { code_issued: 'Kode dibuat, belum dicek', not_found: 'Kode tidak ketemu di bio', review: 'Minta cek manual', rejected: 'Ditolak' };
const profile = (a: LinkedAccount) => a.profile_url ?? (a.platform === 'tiktok' ? `https://www.tiktok.com/@${a.handle}`
  : a.platform === 'instagram' ? `https://www.instagram.com/${a.handle}` : a.platform === 'youtube' ? `https://www.youtube.com/@${a.handle}` : null);

// Accounts creators linked with the bio code (creator_platforms). OAuth login is not used.
export function Connections() {
  const [tab, setTab] = useState(TABS[0]!);
  const [search, setSearch] = useState('');
  const [sel, setSel] = useState<string | null>(null);
  const list = useLoad(() => listLinkedAccounts(tab.f, search), [tab.f, search]);
  useEffect(() => setSel(null), [tab.f]);
  const a = list.data?.find((x) => x.id === sel) ?? null;
  const creators = new Set(list.data?.map((x) => x.creator_id)).size;
  return (
    <>
      <div className="page-head">
        <div><h1>Koneksi akun</h1><p className="sub">Akun TikTok/Instagram/YouTube yang dihubungkan kreator lewat kode bio. Terverifikasi = kode pernah ada di bio akun itu.</p></div>
        <input type="search" placeholder="Cari nama, username, handle…" value={search} onChange={(e) => setSearch(e.target.value)} style={{ maxWidth: 280 }} />
      </div>
      <BioQueue />
      <div className="tabs">{TABS.map((x) => (
        <button key={x.f} className={`tab ${tab.f === x.f ? 'on' : ''}`} onClick={() => setTab(x)}>{x.label}
          {tab.f === x.f && list.data ? <span className="count">{list.data.length}</span> : null}</button>
      ))}</div>
      {list.data ? <p className="sub" style={{ margin: '0 0 10px' }}>{num(list.data.length)} akun · {num(creators)} kreator</p> : null}
      <div className="split">
        <div className="list">
          {list.error ? <div className="notice error" style={{ margin: 12 }}>{list.error}</div> : null}
          {list.data && !list.data.length ? <div className="empty">Belum ada akun di sini.</div> : null}
          {list.data?.map((x) => (
            <button key={x.id} className={`list-item ${sel === x.id ? 'on' : ''}`} onClick={() => setSel(x.id)}>
              <div className="row"><span className="title">{PLATFORM[x.platform] ?? x.platform} @{x.handle}</span>
                {x.verified_at ? <span className="badge success">Terverifikasi</span> : <span className="badge warning">{BIO[x.bio_status ?? ''] ?? 'Belum verifikasi'}</span>}</div>
              <div className="meta">{x.founding ? <><Founding /> </> : null}{x.full_name ?? '—'}{x.username ? ` · @${x.username}` : ''} · {num(x.clips)} klip
                {x.other_creators ? <b style={{ color: 'var(--danger)' }}> · dipakai {x.other_creators} kreator lain</b> : null}</div>
            </button>
          ))}
        </div>
        <div className="detail">{a ? <Detail key={a.id + (a.verified_at ?? '')} a={a} onDone={list.reload} /> : <div className="empty">Pilih akun dari daftar.</div>}</div>
      </div>
    </>
  );
}

function Detail({ a, onDone }: { a: LinkedAccount; onDone: () => Promise<void> }) {
  const [reason, setReason] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  async function revoke() {
    if (!reason.trim()) return setError('Tulis alasan; kreator akan menerimanya.');
    if (!confirm(`Cabut verifikasi ${PLATFORM[a.platform] ?? a.platform} @${a.handle}?`)) return;
    setBusy(true); setError(null);
    try { await unverifyPlatform(a.id, reason.trim()); await onDone(); } catch (e) { setError(adminError(e)); } finally { setBusy(false); }
  }
  const url = profile(a);
  return (
    <>
      <h2>{PLATFORM[a.platform] ?? a.platform} @{a.handle}</h2>
      <p className="sub">{a.full_name ?? '—'}{a.username ? ` · @${a.username}` : ''} · dihubungkan {dt(a.linked_at)}</p>
      <div className="section card">
        <div className="mrow"><span>Status</span>{a.verified_at ? <span className="badge success">Terverifikasi</span> : <span className="badge warning">{BIO[a.bio_status ?? ''] ?? 'Belum verifikasi'}</span>}</div>
        {a.verified_at ? <div className="mrow"><span>Diverifikasi</span><span>{dt(a.verified_at)}</span></div> : null}
        {a.followers != null ? <div className="mrow"><span>Followers (saat dihubungkan)</span><b>{num(a.followers)}</b></div> : null}
        <div className="mrow"><span>Klip dari akun ini</span><b>{num(a.clips)} · {num(a.clips_paid)} dibayar</b></div>
        <div className="mrow"><span>Dicek bot terakhir</span><span>{a.last_check_at ? ago(a.last_check_at) : 'Belum ada'}</span></div>
        {url ? <div className="mrow"><span>Profil</span><a href={url} target="_blank" rel="noopener">{url.replace(/^https:\/\/(www\.)?/, '')}</a></div> : null}
        {a.bio_note ? <div className="notice info" style={{ marginTop: 10 }}>{a.bio_note}</div> : null}
        {a.other_creators ? <div className="notice error" style={{ marginTop: 10 }}>Handle ini juga dihubungkan oleh {a.other_creators} kreator lain. Pastikan siapa pemilik aslinya.</div> : null}
      </div>
      {a.verified_at ? (
        <div className="section card">
          <label className="field">Alasan mencabut verifikasi (dikirim ke kreator)<textarea rows={2} value={reason} onChange={(e) => setReason(e.target.value)} placeholder="Contoh: akun dipakai bersama kreator lain" /></label>
          {error ? <div className="notice error">{error}</div> : null}
          <div className="actions"><button className="btn danger" disabled={busy} onClick={revoke}>Cabut verifikasi</button></div>
        </div>
      ) : null}
    </>
  );
}

// Accounts whose bio code couldn't be read automatically (or the creator asked for a manual check).
function BioQueue() {
  const q = useLoad(listBioReviews, []);
  const [busy, setBusy] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  if (!q.data?.length) return q.error ? <div className="notice error">{q.error}</div> : null;
  async function decide(r: BioReview, ok: boolean) {
    const note = ok ? null : prompt(`Kenapa @${r.handle} ditolak? (dikirim ke kreator)`, 'Kode tidak ada di bio');
    if (!ok && !note) return;
    setBusy(r.id); setError(null);
    try { await reviewBio(r.id, ok, note); await q.reload(); } catch (e) { setError(adminError(e)); } finally { setBusy(null); }
  }
  const url = (r: BioReview) => r.profile_url ?? (r.platform === 'tiktok' ? `https://www.tiktok.com/@${r.handle}` : `https://www.instagram.com/${r.handle}`);
  return (
    <div className="section card" style={{ marginBottom: 16 }}>
      <h2 style={{ margin: 0 }}>Cek kode bio · {q.data.length}</h2>
      <p className="sub" style={{ margin: '4px 0 10px' }}>Buka profilnya, pastikan kode di bawah ada di bio, lalu verifikasi. Bio tidak bisa dibaca otomatis atau kreator minta cek manual.</p>
      {error ? <div className="notice error">{error}</div> : null}
      {q.data.map((r) => (
        <div key={r.id} className="mrow" style={{ gap: 12, flexWrap: 'wrap' }}>
          <span><b>{PLATFORM[r.platform] ?? r.platform} <a href={url(r)} target="_blank" rel="noopener">@{r.handle}</a></b><br />
            <span className="sub">{r.full_name ?? '—'}{r.username ? ` · @${r.username}` : ''}{r.bio_note ? ` · ${r.bio_note}` : ''}</span></span>
          <code style={{ fontSize: 15, fontWeight: 700, letterSpacing: 1 }}>{r.bio_code}</code>
          <span className="actions" style={{ margin: 0 }}>
            <button className="btn" disabled={busy === r.id} onClick={() => decide(r, true)}>Verifikasi</button>
            <button className="btn secondary" disabled={busy === r.id} onClick={() => decide(r, false)}>Tolak</button>
          </span>
        </div>
      ))}
    </div>
  );
}
