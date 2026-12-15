import { Fragment, useState } from 'react';
import { fetchClientErrors, resolveClientError, type ClientError } from '../lib/api';
import { adminError } from '../lib/errors';
import { ago, num } from '../lib/format';
import { useLoad } from '../lib/useLoad';

const CTX: Record<string, string> = { render: 'Halaman crash', 'window.onerror': 'Error JavaScript', unhandledrejection: 'Promise gagal', unmapped: 'Pesan "Terjadi kesalahan"' };

// Error log (0099): what broke for creators in the app, grouped by message. Mark one as fixed after a deploy.
export function Errors() {
  const [days, setDays] = useState(7);
  const q = useLoad(() => fetchClientErrors(days), [days]);
  const [open, setOpen] = useState<string | null>(null);
  const [error, setError] = useState<string | null>(null);
  async function resolve(e: ClientError) {
    setError(null);
    try { await resolveClientError(e.message); await q.reload(); } catch (err) { setError(adminError(err)); }
  }
  const openCount = q.data?.filter((e) => !e.resolved).length ?? 0;

  return (
    <>
      <div className="page-head">
        <div><h1>Error log</h1><p className="sub">Crash & error tak terduga yang dialami kreator di app. Dikelompokkan per pesan; tandai "Sudah diperbaiki" setelah fix-nya tayang.</p></div>
        <div className="tabs" role="tablist" style={{ margin: 0 }}>
          {[1, 7, 30].map((r) => <button key={r} role="tab" aria-selected={days === r} className={`tab ${days === r ? 'on' : ''}`} onClick={() => setDays(r)}>{r === 1 ? '24 jam' : `${r} hari`}</button>)}
        </div>
      </div>
      {q.error || error ? <div className="notice error">{q.error ?? error}</div> : null}
      {q.data && !q.data.length ? <div className="empty">Tidak ada error di periode ini.</div> : null}
      {q.data?.length ? (
        <div className="section panel">
          <h2>{openCount} belum diperbaiki</h2>
          <table>
            <thead><tr><th>Error</th><th>Jenis</th><th className="n">Kejadian</th><th className="n">Kreator</th><th>Terakhir</th><th /></tr></thead>
            <tbody>{q.data.map((e) => (
              <Fragment key={e.message}>
                <tr style={e.resolved ? { opacity: 0.5 } : undefined}>
                  <td style={{ maxWidth: 420 }}>
                    <button className="linkish" onClick={() => setOpen(open === e.message ? null : e.message)} style={{ all: 'unset', cursor: 'pointer', wordBreak: 'break-word' }}>
                      {e.message}{e.code ? <span className="sub"> · {e.code}</span> : null}
                    </button>
                    {e.path ? <div className="sub">{e.path}</div> : null}
                  </td>
                  <td className="sub">{CTX[e.context ?? ''] ?? e.context ?? '—'}</td>
                  <td className="n">{num(e.hits)}</td>
                  <td className="n">{num(e.users)}</td>
                  <td className="sub">{ago(e.last_at)}</td>
                  <td className="n">{e.resolved ? <span className="badge success">Diperbaiki</span> : <button className="btn secondary" onClick={() => resolve(e)}>Sudah diperbaiki</button>}</td>
                </tr>
                {open === e.message ? (
                  <tr><td colSpan={6}>
                    {e.ua ? <div className="sub">{e.ua}</div> : null}
                    {e.stack ? <pre style={{ whiteSpace: 'pre-wrap', fontSize: 12, maxHeight: 260, overflow: 'auto', margin: '8px 0 0' }}>{e.stack}</pre> : <span className="sub">Tanpa stack trace.</span>}
                  </td></tr>
                ) : null}
              </Fragment>
            ))}</tbody>
          </table>
        </div>
      ) : null}
    </>
  );
}
