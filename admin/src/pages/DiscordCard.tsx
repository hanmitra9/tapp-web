import { useState } from 'react';
import { discordPostCampaign, discordStatus, discordTest, setDiscord } from '../lib/api';
import { adminError } from '../lib/errors';
import { ago } from '../lib/format';
import { useLoad } from '../lib/useLoad';

// Discord (0080): paste a channel webhook; every campaign that goes active is posted there once.
export function DiscordCard() {
  const s = useLoad(discordStatus, []);
  const [url, setUrl] = useState('');
  const [busy, setBusy] = useState<string | null>(null);
  const [msg, setMsg] = useState<{ tone: 'error' | 'info'; text: string } | null>(null);
  async function run(key: string, fn: () => Promise<unknown>, ok: string) {
    setBusy(key); setMsg(null);
    try { await fn(); setMsg({ tone: 'info', text: ok }); await s.reload(); }
    catch (e) { setMsg({ tone: 'error', text: adminError(e) }); } finally { setBusy(null); }
  }
  // Discord answers 204 on success; the result arrives a moment after the post.
  const last = s.data?.last_sent_at ? (s.data.last_status && s.data.last_status < 300 ? `Terakhir terkirim ${ago(s.data.last_sent_at)}`
    : s.data.last_status ? `Terakhir gagal (${s.data.last_status}) ${ago(s.data.last_sent_at)}: cek webhook` : `Terakhir dikirim ${ago(s.data.last_sent_at)}`) : null;

  return (
    <div className="card section" style={{ display: 'grid', gap: 12 }}>
      <div className="actions" style={{ justifyContent: 'space-between' }}>
        <h3 style={{ margin: 0 }}>Discord</h3>
        {s.data ? <span className={`badge ${s.data.connected && s.data.enabled ? 'success' : ''}`}>{s.data.connected ? (s.data.enabled ? 'Terhubung' : 'Dijeda') : 'Belum terhubung'}</span> : null}
      </div>
      <p className="sub" style={{ margin: 0 }}>Campaign yang baru aktif otomatis diposting ke channel Discord (sekali per campaign).
        Buat webhook: Discord → pengaturan channel → Integrations → Webhooks → New Webhook → Copy Webhook URL.</p>
      {s.error ? <div className="notice error">{s.error}</div> : null}
      <label className="field">Webhook URL {s.data?.webhook_hint ? <span className="sub">(tersimpan {s.data.webhook_hint})</span> : null}
        <input type="password" autoComplete="off" value={url} onChange={(e) => setUrl(e.target.value)} placeholder="https://discord.com/api/webhooks/…" />
      </label>
      {s.data ? (
        <div className="actions" style={{ alignItems: 'center' }}>
          <label style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
            <input type="checkbox" checked={s.data.mention_all} onChange={(e) => run('mention', () => setDiscord(null, null, e.target.checked), 'Disimpan.')} /> Mention @everyone
          </label>
          {s.data.connected ? <label style={{ display: 'flex', gap: 6, alignItems: 'center' }}>
            <input type="checkbox" checked={s.data.enabled} onChange={(e) => run('enabled', () => setDiscord(null, e.target.checked, null), 'Disimpan.')} /> Kirim otomatis
          </label> : null}
        </div>
      ) : null}
      <div className="actions">
        <button className="btn" disabled={!url.trim() || !!busy} onClick={() => run('save', () => setDiscord(url.trim(), true, null).then(() => setUrl('')), 'Webhook tersimpan. Coba kirim tes.')}>
          {busy === 'save' ? 'Menyimpan…' : 'Simpan webhook'}</button>
        <button className="btn secondary" disabled={!s.data?.connected || !!busy} onClick={() => run('test', discordTest, 'Pesan tes dikirim. Cek channel Discord-mu.')}>Kirim tes</button>
        {s.data?.connected ? <button className="btn danger secondary" disabled={!!busy}
          onClick={() => { if (confirm('Putuskan Discord?')) void run('remove', () => setDiscord('', null, null), 'Discord diputuskan.'); }}>Putuskan</button> : null}
      </div>
      {last ? <p className="sub" style={{ margin: 0 }}>{last}</p> : null}
      {msg ? <div className={`notice ${msg.tone}`}>{msg.text}</div> : null}
      {s.data?.connected && s.data.campaigns.length ? (
        <table>
          <thead><tr><th>Campaign aktif</th><th>Di Discord</th><th /></tr></thead>
          <tbody>{s.data.campaigns.map((c) => (
            <tr key={c.id}><td>{c.title}</td><td>{c.posted_at ? ago(c.posted_at) : 'Belum'}</td>
              <td className="n"><button className="btn secondary" disabled={!!busy}
                onClick={() => run(c.id, () => discordPostCampaign(c.id), `"${c.title}" dikirim ke Discord.`)}>{c.posted_at ? 'Kirim ulang' : 'Kirim sekarang'}</button></td></tr>
          ))}</tbody>
        </table>
      ) : null}
    </div>
  );
}
