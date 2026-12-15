import { useEffect, useState } from 'react';
import { useOutletContext } from 'react-router-dom';
import { blacklistCreator, listCreators, setCreatorStatus, setFoundingClipper, verifyPlatform, type AdminCreator, type CreatorStatus } from '../lib/api';
import { adminError } from '../lib/errors';
import { Founding } from '../lib/founding';
import { dt, num } from '../lib/format';
import { useLoad } from '../lib/useLoad';

const TABS: { s: CreatorStatus; label: string }[] = [
  { s: 'active', label: 'Aktif' }, { s: 'suspended', label: 'Ditangguhkan' },
  { s: 'pending', label: 'Belum onboarding' }, { s: 'banned', label: 'Ditutup' },
];
// Allowed moves mirror admin_set_creator_status.
const ACTIONS: Record<CreatorStatus, { to: CreatorStatus; label: string; cls: string }[]> = {
  verified: [{ to: 'suspended', label: 'Tangguhkan', cls: 'warn' }, { to: 'banned', label: 'Tutup akun', cls: 'danger' }],
  active: [{ to: 'suspended', label: 'Tangguhkan', cls: 'warn' }, { to: 'banned', label: 'Tutup akun', cls: 'danger' }],
  suspended: [{ to: 'active', label: 'Aktifkan kembali', cls: '' }, { to: 'banned', label: 'Tutup akun', cls: 'danger' }],
  pending: [{ to: 'suspended', label: 'Tangguhkan', cls: 'warn' }, { to: 'banned', label: 'Tutup akun', cls: 'danger' }],
  banned: [],
};

// Bot states from the bio-code check (0039). Manual verify only when the bot couldn't read the profile ('review').
const BIO_LABEL: Record<string, string> = {
  code_issued: 'Kode dibuat, belum dicek', not_found: 'Kode tidak ditemukan', review: 'Bot gagal cek, perlu manual', rejected: 'Ditolak',
};

export function Creators() {
  const { refreshCounts } = useOutletContext<{ refreshCounts: () => void }>();
  const [tab, setTab] = useState<CreatorStatus>('active');
  const [search, setSearch] = useState('');
  const [selected, setSelected] = useState<string | null>(null);
  const list = useLoad(() => listCreators(tab, search), [tab, search]);
  useEffect(() => setSelected(null), [tab]);
  const current = list.data?.find((c) => c.user_id === selected) ?? null;

  return (
    <>
      <div className="page-head">
        <div><h1>Kreator</h1><p className="sub">Kreator aktif otomatis setelah email terverifikasi. Akun sosial diverifikasi lewat kode di bio, atau manual di sini.</p></div>
        <input type="search" placeholder="Cari nama atau username…" value={search} onChange={(e) => setSearch(e.target.value)} style={{ maxWidth: 280 }} />
      </div>
      <div className="tabs" role="tablist">
        {TABS.map((t) => <button key={t.s} role="tab" aria-selected={tab === t.s} className={`tab ${tab === t.s ? 'on' : ''}`} onClick={() => setTab(t.s)}>{t.label}</button>)}
      </div>
      <div className="split">
        <div className="list">
          {list.error ? <div className="notice error" style={{ margin: 12 }}>{list.error}</div> : null}
          {list.data && !list.data.length ? <div className="empty">Tidak ada kreator di sini.</div> : null}
          {list.data?.map((c) => (
            <button key={c.user_id} className={`list-item ${selected === c.user_id ? 'on' : ''}`} onClick={() => setSelected(c.user_id)}>
              <div className="row"><span className="title">{c.profile?.full_name ?? '—'}</span>{c.profile?.founding_clipper_at ? <Founding label="Founding" /> : <span className="sub">{c.tier}</span>}</div>
              <div className="meta">@{c.profile?.username ?? '—'} · {c.platforms.map((p) => p.platform).join(', ') || 'tanpa akun'} · {c.niches.join(', ')}</div>
            </button>
          ))}
        </div>
        <div className="detail">
          {current ? <CreatorDetail c={current} onChanged={async () => { await list.reload(); refreshCounts(); }} /> : <div className="empty">Pilih kreator dari daftar.</div>}
        </div>
      </div>
    </>
  );
}

// Permanent ban: every identity this creator used (email, social handles, payout accounts) goes on the blacklist.
function BlacklistCard({ c, onDone }: { c: AdminCreator; onDone: () => Promise<void> }) {
  const [open, setOpen] = useState(false);
  const [reason, setReason] = useState('');
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<{ ok: boolean; t: string } | null>(null);
  async function go() {
    if (!reason.trim()) return setMsg({ ok: false, t: 'Alasan wajib diisi.' });
    if (!confirm(`Blacklist permanen ${c.profile?.full_name ?? 'kreator ini'}? Email, akun sosial, dan rekeningnya diblokir.`)) return;
    setBusy(true); setMsg(null);
    try { const n = await blacklistCreator(c.user_id, reason.trim()); setMsg({ ok: true, t: `${n} identitas masuk blacklist. Akun di-banned.` }); setOpen(false); await onDone(); }
    catch (e) { setMsg({ ok: false, t: adminError(e) }); } finally { setBusy(false); }
  }
  return (
    <div className="section card">
      <h3 style={{ margin: 0 }}>Blacklist permanen</h3>
      <p className="sub" style={{ margin: 0 }}>Untuk kecurangan terbukti (bot, akun palsu, penipuan). Email, akun sosial, dan rekening kreator ini tidak bisa dipakai lagi di TAPP.</p>
      {open ? <label className="field">Alasan<textarea value={reason} onChange={(e) => setReason(e.target.value)} /></label> : null}
      {msg ? <div className={`notice ${msg.ok ? 'ok' : 'error'}`}>{msg.t}</div> : null}
      <div className="actions">
        {open ? <><button className="btn danger" disabled={busy} onClick={go}>{busy ? 'Memproses…' : 'Konfirmasi blacklist'}</button>
          <button className="btn secondary" onClick={() => setOpen(false)}>Batal</button></>
          : <button className="btn danger" onClick={() => setOpen(true)}>Blacklist kreator</button>}
      </div>
    </div>
  );
}

function CreatorDetail({ c, onChanged }: { c: AdminCreator; onChanged: () => Promise<void> }) {
  const [action, setAction] = useState<CreatorStatus | null>(null);
  const [reason, setReason] = useState('');
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const needsReason = action === 'suspended' || action === 'banned';

  async function confirm() {
    if (!action) return;
    if (needsReason && !reason.trim()) return setError('Alasan wajib diisi — kreator akan melihatnya.');
    setBusy(true); setError(null);
    try { await setCreatorStatus(c.user_id, action, reason.trim() || null); setAction(null); setReason(''); await onChanged(); }
    catch (e) { setError(adminError(e)); }
    finally { setBusy(false); }
  }
  async function toggle(id: string, v: boolean) {
    setError(null);
    try { await verifyPlatform(id, v); await onChanged(); } catch (e) { setError(adminError(e)); }
  }

  return (
    <>
      <h2>{c.profile?.full_name} <span className="sub">@{c.profile?.username}</span></h2>
      <p className="sub">Status {c.status} · level {c.tier} · reliabilitas {Number(c.reliability_score)} · onboarding {dt(c.onboarding_completed_at)}</p>
      {c.status_reason ? <div className="notice warn">Alasan status: {c.status_reason}</div> : null}

      <div className="section">
        <h3>Akun sosial</h3>
        <p className="sub" style={{ margin: 0 }}>Diverifikasi otomatis oleh bot lewat kode di bio. Verifikasi manual hanya muncul kalau bot tidak bisa membaca profilnya.</p>
        <table>
          <thead><tr><th>Platform</th><th>Handle</th><th className="n">Followers</th><th>Status</th><th /></tr></thead>
          <tbody>{c.platforms.map((p) => (
            <tr key={p.id}>
              <td>{p.platform}{p.platform === c.main_platform ? ' (utama)' : ''}</td>
              <td>{p.profile_url ? <a href={p.profile_url} target="_blank" rel="noreferrer noopener">@{p.handle} ↗</a> : `@${p.handle}`}</td>
              <td className="n">{num(p.followers)}</td>
              <td>{p.verified_at ? <span className="badge success">Terverifikasi</span> : <span className={`badge ${p.bio_status === 'review' ? 'warning' : ''}`}>{BIO_LABEL[p.bio_status ?? ''] ?? 'Belum pasang kode'}</span>}</td>
              <td className="n">{p.verified_at || p.bio_status === 'review'
                ? <button className="btn secondary" onClick={() => toggle(p.id, !p.verified_at)}>{p.verified_at ? 'Batalkan' : 'Verifikasi manual'}</button> : null}</td>
            </tr>
          ))}</tbody>
        </table>
      </div>

      <FoundingCard c={c} onDone={onChanged} />

      <BlacklistCard c={c} onDone={onChanged} />

      <dl className="kv" style={{ marginTop: 24 }}>
        <div><dt>Negara</dt><dd>{c.profile?.country ?? '—'}</dd></div>
        <div><dt>Niche</dt><dd>{c.niches.join(', ') || '—'}</dd></div>
        <div><dt>Jenis konten</dt><dd>{c.content_categories.join(', ') || '—'}</dd></div>
        <div><dt>Pengalaman</dt><dd>{c.experience_level ?? '—'}</dd></div>
        <div><dt>Gaya konten</dt><dd>{c.content_style ?? '—'}</dd></div>
        <div><dt>Penonton</dt><dd>{[c.audience.countries, c.audience.age_ranges, c.audience.languages].map((x) => (x ?? []).join(', ')).filter(Boolean).join(' · ') || '—'}</dd></div>
        <div><dt>Metode pencairan</dt><dd>{c.payout[0] ? `${c.payout[0].provider} · ${c.payout[0].account_name}` : 'Belum ada'}</dd></div>
      </dl>

      {ACTIONS[c.status].length ? (
        <div className="section card">
          <h2>Ubah status</h2>
          <div className="actions">
            {ACTIONS[c.status].map((a) => (
              <button key={a.to} className={`btn ${a.cls}`} onClick={() => { setAction(a.to); setError(null); }}
                style={action === a.to ? { outline: '2px solid var(--blue)' } : undefined}>{a.label}</button>
            ))}
          </div>
          {needsReason ? <label className="field">Alasan (dilihat kreator)<textarea value={reason} onChange={(e) => setReason(e.target.value)} /></label> : null}
          {error ? <div className="notice error">{error}</div> : null}
          {action ? <div className="actions"><button className="btn" disabled={busy} onClick={confirm}>{busy ? 'Menyimpan…' : 'Konfirmasi'}</button>
            <button className="btn secondary" onClick={() => setAction(null)}>Batal</button></div> : null}
        </div>
      ) : error ? <div className="notice error">{error}</div> : null}
    </>
  );
}

// Founding Clipper badge (0096): shown next to their handle; their clips go to the top of the review queue.
function FoundingCard({ c, onDone }: { c: AdminCreator; onDone: () => Promise<void> }) {
  const on = !!c.profile?.founding_clipper_at;
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState<string | null>(null);
  async function go() {
    setBusy(true); setError(null);
    try { await setFoundingClipper(c.user_id, !on); await onDone(); } catch (e) { setError(adminError(e)); } finally { setBusy(false); }
  }
  return (
    <div className="section">
      <h3>Founding Clipper</h3>
      <p className="sub" style={{ margin: 0 }}>{on ? <>Sejak {dt(c.profile?.founding_clipper_at ?? null)}. <Founding /></> : 'Badge khusus kreator awal. Clip mereka selalu muncul paling atas di antrian review.'}</p>
      {error ? <div className="notice error">{error}</div> : null}
      <div className="actions"><button className={`btn ${on ? 'secondary' : ''}`} disabled={busy} onClick={go}>{busy ? 'Menyimpan…' : on ? 'Cabut badge' : 'Beri badge Founding Clipper'}</button></div>
    </div>
  );
}
