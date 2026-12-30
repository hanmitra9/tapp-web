import { Link } from 'react-router-dom';
import { countPayable, fetchCounts, fetchFunnel, fetchSubmitFailures, fetchWeekly, listCampaigns, type Funnel } from '../lib/api';
import { idr, num } from '../lib/format';
import { useLoad } from '../lib/useLoad';

const STEPS: { k: keyof Funnel; l: string }[] = [
  { k: 'signed_up', l: 'Daftar' }, { k: 'onboarded', l: 'Selesai onboarding' }, { k: 'account_verified', l: 'Akun terverifikasi' }, { k: 'approved', l: 'Disetujui' },
  { k: 'joined_campaign', l: 'Gabung campaign' }, { k: 'submitted', l: 'Submit konten' }, { k: 'approved_submission', l: 'Submission disetujui' },
  { k: 'earned', l: 'Dapat saldo' }, { k: 'paid_out', l: 'Sudah dicairkan' },
];
const KEY_EVENTS = ['signup_completed', 'onboarding_completed', 'campaign_joined', 'submission_submitted', 'submission_approved', 'payout_completed'];

export function Dashboard() {
  const counts = useLoad(fetchCounts, []);
  const funnel = useLoad(fetchFunnel, []);
  const weekly = useLoad(fetchWeekly, []);
  const payable = useLoad(countPayable, []);
  const fails = useLoad(fetchSubmitFailures, []);
  const camps = useLoad(() => listCampaigns(['active', 'ending']), []);
  const live = camps.data ?? [];
  const tot = live.reduce((a, c) => ({ budget: a.budget + c.budget, earned: a.earned + c.earned }), { budget: 0, earned: 0 });
  const d = counts.data;
  const items = d ? [
    { v: d.pending_review, l: 'Submission menunggu review', to: '/submissions?q=review' },
    { v: d.flagged, l: 'Submission ditandai', to: '/submissions?q=flagged' },
    { v: payable.data ?? 0, l: 'Diterima, belum dibayar', to: '/submissions?q=payable' },
    { v: d.campaigns_pending, l: 'Campaign menunggu persetujuan', to: '/campaigns' },
    { v: d.disputes_open, l: 'Keberatan terbuka', to: '/disputes' },
    { v: d.tickets_open, l: 'Tiket support terbuka', to: '/support' },
  ] : [];
  const f = funnel.data;
  const top = f ? Math.max(f.signed_up, 1) : 1;
  const weeks = [...new Set((weekly.data ?? []).map((r) => r.week))].slice(0, 6);
  const cell = (w: string, e: string) => weekly.data?.find((r) => r.week === w && r.event === e)?.users ?? 0;

  return (
    <>
      <div className="page-head"><div><h1>Ringkasan</h1><p className="sub">Pekerjaan operasional yang menunggu tindakan, dan kesehatan funnel kreator.</p></div></div>
      {counts.error ? <div className="notice error">{counts.error}</div> : null}
      <div className="stats">
        {items.map((i) => <Link key={i.l} to={i.to} className="stat"><span className="v">{i.v}</span><span className="l">{i.l}</span></Link>)}
      </div>

      <div className="section panel">
        <h2>Sisa modal</h2>
        <p className="sub" style={{ margin: 0 }}>Budget kreator campaign aktif dikurangi penghasilan kreator yang sudah tercatat.</p>
        {camps.error ? <div className="notice error">{camps.error}</div> : null}
        {live.length ? (
          <table>
            <thead><tr><th>Campaign</th><th className="n">Modal</th><th className="n">Terpakai</th><th className="n">Sisa</th><th className="n">Sisa %</th></tr></thead>
            <tbody>
              {live.map((c) => (
                <tr key={c.id}><td><Link to="/campaigns">{c.title}</Link></td><td className="n">{idr(c.budget)}</td><td className="n">{idr(c.earned)}</td>
                  <td className="n">{idr(Math.max(c.budget - c.earned, 0))}</td><td className="n sub">{c.budget ? `${Math.max(0, Math.round(((c.budget - c.earned) / c.budget) * 100))}%` : '-'}</td></tr>
              ))}
              <tr><td><b>Total</b></td><td className="n"><b>{idr(tot.budget)}</b></td><td className="n"><b>{idr(tot.earned)}</b></td><td className="n"><b>{idr(Math.max(tot.budget - tot.earned, 0))}</b></td>
                <td className="n sub">{tot.budget ? `${Math.max(0, Math.round(((tot.budget - tot.earned) / tot.budget) * 100))}%` : '-'}</td></tr>
            </tbody>
          </table>
        ) : camps.data ? <p className="sub">Tidak ada campaign aktif.</p> : null}
      </div>

      <div className="section panel">
        <h2>Funnel aktivasi kreator</h2>
        <p className="sub" style={{ margin: 0 }}>Jumlah kreator yang pernah mencapai tiap tahap. Persentase dihitung dari tahap sebelumnya.</p>
        {funnel.error ? <div className="notice error">{funnel.error}</div> : null}
        {f ? (
          <table>
            <tbody>{STEPS.map((s, i) => {
              const v = f[s.k]; const prev = i ? f[STEPS[i - 1]!.k] : v;
              return (
                <tr key={s.k}>
                  <td style={{ width: 200 }}>{s.l}</td>
                  <td><div style={{ height: 10, width: `${Math.max(1, (v / top) * 100)}%`, background: 'linear-gradient(90deg, var(--blue-deep), var(--blue), var(--blue-light))', borderRadius: 999 }} /></td>
                  <td className="n" style={{ width: 80 }}>{num(v)}</td>
                  <td className="n sub" style={{ width: 80 }}>{i && prev ? `${Math.round((v / prev) * 100)}%` : ''}</td>
                </tr>
              );
            })}</tbody>
          </table>
        ) : null}
      </div>

      <div className="section panel">
        <h2>Gagal submit</h2>
        <p className="sub" style={{ margin: 0 }}>Percobaan tempel link atau submit klip yang ditolak, 30 hari terakhir (50 terbaru).</p>
        {fails.error ? <div className="notice error">{fails.error}</div> : null}
        {fails.data?.length ? (
          <table>
            <thead><tr><th>Waktu</th><th>Kreator</th><th>Campaign</th><th>Tahap</th><th>Alasan</th><th>Link</th></tr></thead>
            <tbody>{fails.data.map((r) => (
              <tr key={r.id}>
                <td className="sub">{new Date(r.created_at).toLocaleString('id-ID', { day: 'numeric', month: 'short', hour: '2-digit', minute: '2-digit' })}</td>
                <td>{r.username ? `@${r.username}` : r.full_name ?? '-'}</td>
                <td>{r.campaign ?? '-'}</td>
                <td>{r.stage === 'link' ? 'Tempel link' : 'Submit'}</td>
                <td>{r.reason}</td>
                <td>{r.url && /^https:\/\//i.test(r.url) ? <a href={r.url} target="_blank" rel="noreferrer">buka</a> : '-'}</td>
              </tr>
            ))}</tbody>
          </table>
        ) : fails.data ? <p className="sub">Belum ada percobaan gagal.</p> : null}
      </div>

      <div className="section panel">
        <h2>Kreator aktif per minggu</h2>
        <p className="sub" style={{ margin: 0 }}>Kreator unik yang melakukan tiap aksi (dari event server).</p>
        {weekly.error ? <div className="notice error">{weekly.error}</div> : null}
        {weeks.length ? (
          <table>
            <thead><tr><th>Minggu</th>{KEY_EVENTS.map((e) => <th key={e} className="n">{e.replace(/_/g, ' ')}</th>)}</tr></thead>
            <tbody>{weeks.map((w) => (
              <tr key={w}><td>{new Date(w).toLocaleDateString('id-ID', { day: 'numeric', month: 'short' })}</td>
                {KEY_EVENTS.map((e) => <td key={e} className="n">{num(cell(w, e))}</td>)}</tr>
            ))}</tbody>
          </table>
        ) : weekly.data ? <p className="sub">Belum ada aktivitas.</p> : null}
      </div>
    </>
  );
}
