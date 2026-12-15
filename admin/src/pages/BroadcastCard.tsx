import { useState } from 'react';
import { broadcastPreview, listBroadcasts, sendBroadcast, type Segment } from '../lib/api';
import { adminError } from '../lib/errors';
import { dt, num } from '../lib/format';
import { useLoad } from '../lib/useLoad';

const SEGMENTS: [Segment, string][] = [
  ['all', 'Semua kreator aktif'], ['unverified', 'Belum verifikasi akun'], ['no_payout', 'Belum isi metode pencairan'],
  ['no_clip', 'Belum pernah submit klip'], ['founding', 'Founding Clipper'],
];
const LABEL = Object.fromEntries(SEGMENTS) as Record<Segment, string>;
const LINKS: [string, string][] = [['', 'Tanpa link'], ['/dashboard', 'Beranda'], ['/dashboard/campaigns', 'Daftar campaign'],
  ['/profile/socials', 'Verifikasi akun'], ['/profile/payout', 'Metode pencairan'], ['/referral', 'Ajak teman'], ['/dashboard/earnings', 'Saldo']];

// Broadcast (0099): one message to a creator segment as an in-app notification (+ push), optionally also by email.
export function BroadcastCard() {
  const [segment, setSegment] = useState<Segment>('all');
  const [title, setTitle] = useState('');
  const [body, setBody] = useState('');
  const [link, setLink] = useState('');
  const [email, setEmail] = useState(false);
  const [busy, setBusy] = useState(false);
  const [msg, setMsg] = useState<{ ok: boolean; t: string } | null>(null);
  const preview = useLoad(() => broadcastPreview(segment), [segment]);
  const log = useLoad(listBroadcasts, []);
  const p = preview.data;

  async function send() {
    setMsg(null);
    if (!title.trim() || !body.trim()) return setMsg({ ok: false, t: 'Judul dan isi wajib diisi.' });
    const n = p?.recipients ?? 0;
    if (!n) return setMsg({ ok: false, t: 'Tidak ada penerima di segmen ini.' });
    if (!confirm(`Kirim ke ${n} kreator (${LABEL[segment]})${email ? ` + email ke ${p?.emailable ?? 0} orang` : ''}? Tidak bisa dibatalkan.`)) return;
    setBusy(true);
    try {
      const r = await sendBroadcast({ segment, title: title.trim(), body: body.trim(), link: link || null, email });
      setMsg({ ok: true, t: `Terkirim ke ${r.notified} kreator${email ? `, email ${r.emailed}` : ''}.` });
      setTitle(''); setBody(''); setLink(''); setEmail(false); await log.reload();
    } catch (e) { setMsg({ ok: false, t: adminError(e) }); } finally { setBusy(false); }
  }

  return (
    <div className="card section" style={{ display: 'grid', gap: 12 }}>
      <div>
        <h3 style={{ margin: 0 }}>Kirim notifikasi</h3>
        <p className="sub" style={{ margin: '4px 0 0' }}>Masuk ke lonceng notifikasi kreator + push (kalau diaktifkan). Bisa sekalian dikirim lewat email.</p>
      </div>
      <div className="grid3">
        <label className="field">Penerima<select value={segment} onChange={(e) => setSegment(e.target.value as Segment)}>
          {SEGMENTS.map(([k, l]) => <option key={k} value={k}>{l}</option>)}</select></label>
        <label className="field">Tombol buka<select value={link} onChange={(e) => setLink(e.target.value)}>
          {LINKS.map(([k, l]) => <option key={k} value={k}>{l}</option>)}</select></label>
        <label className="field" style={{ alignSelf: 'end', display: 'flex', alignItems: 'center', gap: 8, minHeight: 40 }}>
          <input type="checkbox" checked={email} onChange={(e) => setEmail(e.target.checked)} style={{ width: 'auto' }} />Kirim email juga
        </label>
      </div>
      <label className="field">Judul (maks 120)<input value={title} maxLength={120} onChange={(e) => setTitle(e.target.value)} placeholder="Campaign baru sudah buka" /></label>
      <label className="field">Isi (maks 1000)<textarea value={body} maxLength={1000} onChange={(e) => setBody(e.target.value)} /></label>
      <p className="sub" style={{ margin: 0 }}>{p ? `${num(p.recipients)} kreator${email ? ` · ${num(p.emailable)} bisa dikirimi email` : ''}` : preview.error ?? 'Menghitung…'}</p>
      {msg ? <div className={`notice ${msg.ok ? 'ok' : 'error'}`}>{msg.t}</div> : null}
      <div className="actions"><button className="btn" disabled={busy} onClick={send}>{busy ? 'Mengirim…' : 'Kirim'}</button></div>
      {log.data?.length ? (
        <table>
          <thead><tr><th>Waktu</th><th>Judul</th><th>Penerima</th><th className="n">Notif</th><th className="n">Email</th></tr></thead>
          <tbody>{log.data.map((b) => <tr key={b.at}><td className="sub">{dt(b.at)}</td><td>{b.title}</td><td className="sub">{LABEL[b.segment] ?? b.segment}</td>
            <td className="n">{num(b.notified)}</td><td className="n">{num(b.emailed)}</td></tr>)}</tbody>
        </table>
      ) : null}
    </div>
  );
}
