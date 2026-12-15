import { useState } from 'react';
import { fetchSiteStats } from '../lib/api';
import { num } from '../lib/format';
import { useLoad } from '../lib/useLoad';

const RANGES = [7, 30, 90];

// Website traffic (0099): page views counted by tappcreators.com itself (anonymous browser id, no cookies),
// next to creator sign-ups so the conversion is visible.
export function Traffic() {
  const [days, setDays] = useState(7);
  const q = useLoad(() => fetchSiteStats(days), [days]);
  const d = q.data;
  const peak = d ? Math.max(1, ...d.daily.map((x) => x.visitors)) : 1;
  const conv = d && d.visitors ? `${((d.signups / d.visitors) * 100).toFixed(1)}%` : '—';

  return (
    <>
      <div className="page-head">
        <div><h1>Traffic website</h1><p className="sub">Kunjungan ke tappcreators.com dan berapa yang jadi kreator. Pengunjung dihitung per browser, tanpa cookie & tanpa IP.</p></div>
        <div className="tabs" role="tablist" style={{ margin: 0 }}>
          {RANGES.map((r) => <button key={r} role="tab" aria-selected={days === r} className={`tab ${days === r ? 'on' : ''}`} onClick={() => setDays(r)}>{r} hari</button>)}
        </div>
      </div>
      {q.error ? <div className="notice error">{q.error}</div> : null}
      {d ? (
        <>
          <div className="stats">
            <div className="stat"><span className="v">{num(d.visitors)}</span><span className="l">Pengunjung unik</span></div>
            <div className="stat"><span className="v">{num(d.views)}</span><span className="l">Page view</span></div>
            <div className="stat"><span className="v">{num(d.signups)}</span><span className="l">Kreator daftar</span></div>
            <div className="stat"><span className="v">{conv}</span><span className="l">Konversi pengunjung → daftar</span></div>
            <div className="stat"><span className="v">{d.mobile_pct}%</span><span className="l">Dari HP</span></div>
          </div>

          <div className="section panel">
            <h2>Per hari</h2>
            <table>
              <thead><tr><th>Tanggal</th><th>Pengunjung</th><th className="n">Unik</th><th className="n">View</th><th className="n">Daftar</th></tr></thead>
              <tbody>{[...d.daily].reverse().map((x) => (
                <tr key={x.day}>
                  <td style={{ width: 130 }}>{new Date(x.day + 'T00:00:00').toLocaleDateString('id-ID', { weekday: 'short', day: 'numeric', month: 'short' })}</td>
                  <td><div style={{ height: 10, width: `${Math.max(1, (x.visitors / peak) * 100)}%`, background: 'linear-gradient(90deg, var(--blue-deep), var(--blue), var(--blue-light))', borderRadius: 999 }} /></td>
                  <td className="n" style={{ width: 70 }}>{num(x.visitors)}</td>
                  <td className="n sub" style={{ width: 70 }}>{num(x.views)}</td>
                  <td className="n" style={{ width: 70 }}>{num(x.signups)}</td>
                </tr>
              ))}</tbody>
            </table>
          </div>

          <div className="section panel">
            <h2>Halaman teratas</h2>
            {d.pages.length ? (
              <table><thead><tr><th>Halaman</th><th className="n">Pengunjung</th><th className="n">View</th></tr></thead>
                <tbody>{d.pages.map((p) => <tr key={p.path}><td>{p.path}</td><td className="n">{num(p.visitors)}</td><td className="n sub">{num(p.views)}</td></tr>)}</tbody></table>
            ) : <p className="sub">Belum ada data. Angka mulai terkumpul setelah website versi baru tayang.</p>}
          </div>

          <div className="section panel">
            <h2>Sumber pengunjung</h2>
            <p className="sub" style={{ margin: 0 }}>Dari utm_source kalau ada, kalau tidak dari website asal. "langsung" = ketik alamat, bookmark, atau dari aplikasi (WhatsApp, IG in-app) yang tidak mengirim asal.</p>
            {d.sources.length ? (
              <table><thead><tr><th>Sumber</th><th className="n">Pengunjung</th></tr></thead>
                <tbody>{d.sources.map((s) => <tr key={s.source}><td>{s.source}</td><td className="n">{num(s.visitors)}</td></tr>)}</tbody></table>
            ) : null}
          </div>
        </>
      ) : null}
    </>
  );
}
