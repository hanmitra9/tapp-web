import { useState } from 'react';
import { payoutDiscordStatus, payoutDiscordTest, setPayoutDiscord } from '../lib/api';
import { adminError } from '../lib/errors';
import { ago } from '../lib/format';
import { useLoad } from '../lib/useLoad';

const n = (v: number) => Number(v).toLocaleString('id-ID');

// Discord payout recap (0089): every day at 19.00 WIB the day's views, clips, earning creators and total earned
// are posted with a TAPP image to the #payout channel webhook. Days with no activity are skipped.
export function DiscordPayoutCard() {
  const s = useLoad(payoutDiscordStatus, []);
  const [url, setUrl] = useState('');
  const [busy, setBusy] = useState<string | null>(null);
  const [msg, setMsg] = useState<{ tone: 'error' | 'info'; text: string } | null>(null);
  async function run(key: string, fn: () => Promise<unknown>, ok: string) {
    setBusy(key); setMsg(null);
    try { await fn(); setMsg({ tone: 'info', text: ok }); await s.reload(); }
    catch (e) { setMsg({ tone: 'error', text: adminError(e) }); } finally { setBusy(null); }
  }
  const last = s.data?.last_sent_at ? (s.data.last_status && s.data.last_status < 300 ? `Terakhir terkirim ${ago(s.data.last_sent_at)}`
    : s.data.last_status ? `Terakhir gagal (${s.data.last_status}) ${ago(s.data.last_sent_at)}: cek webhook` : `Terakhir dikirim ${ago(s.data.last_sent_at)}`) : null;
  const t = s.data?.today;

  return (
    <div className="card section" style={{ display: 'grid', gap: 12 }}>
      <div className="actions" style={{ justifyContent: 'space-between' }}>
        <h3 style={{ margin: 0 }}>Discord · Rekap payout harian</h3>
        {s.data ? <span className={`badge ${s.data.connected && s.data.enabled ? 'success' : ''}`}>{s.data.connected ? (s.data.enabled ? 'Terhubung' : 'Dijeda') : 'Belum terhubung'}</span> : null}
      </div>
      <p className="sub" style={{ margin: 0 }}>Setiap hari pukul 19.00 WIB, rekap hari itu (views, klip, creator yang menghasilkan, total dihasilkan creator)
        dikirim dengan gambar TAPP ke channel ini. Hari tanpa aktivitas dilewati. Pakai webhook channel #payout (beda dari webhook campaign).</p>
      {t ? <p className="sub" style={{ margin: 0 }}>Hari ini sejauh ini: {n(t.views)} views · {n(t.clips)} klip · {n(t.creators)} creator · Rp{n(t.earned)}</p> : null}
      {s.error ? <div className="notice error">{s.error}</div> : null}
      <label className="field">Webhook URL #payout {s.data?.webhook_hint ? <span className="sub">(tersimpan {s.data.webhook_hint})</span> : null}
        <input type="password" autoComplete="off" value={url} onChange={(e) => setUrl(e.target.value)} placeholder="https://discord.com/api/webhooks/…" />
      </label>
      {s.data?.connected ? (
        <label style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
          <input type="checkbox" checked={s.data.enabled} onChange={(e) => run('enabled', () => setPayoutDiscord(null, e.target.checked), 'Disimpan.')} /> Kirim otomatis jam 19.00 WIB
        </label>
      ) : null}
      <div className="actions">
        <button className="btn" disabled={!url.trim() || !!busy} onClick={() => run('save', () => setPayoutDiscord(url.trim(), true).then(() => setUrl('')), 'Webhook tersimpan. Coba kirim tes.')}>
          {busy === 'save' ? 'Menyimpan…' : 'Simpan webhook'}</button>
        <button className="btn secondary" disabled={!s.data?.connected || !!busy} onClick={() => run('test', payoutDiscordTest, 'Rekap hari ini dikirim. Cek channel #payout.')}>Kirim rekap hari ini</button>
        {s.data?.connected ? <button className="btn danger secondary" disabled={!!busy}
          onClick={() => { if (confirm('Putuskan webhook payout?')) void run('remove', () => setPayoutDiscord('', null), 'Webhook payout diputuskan.'); }}>Putuskan</button> : null}
      </div>
      {last ? <p className="sub" style={{ margin: 0 }}>{last}</p> : null}
      {msg ? <div className={`notice ${msg.tone}`}>{msg.text}</div> : null}
    </div>
  );
}
