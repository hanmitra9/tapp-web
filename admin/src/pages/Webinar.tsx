import { listWebinarRegs, type WebinarReg } from '../lib/api';
import { dt } from '../lib/format';
import { useLoad } from '../lib/useLoad';

const COLS: [keyof WebinarReg, string][] = [
  ['created_at', 'Waktu'], ['name', 'Nama'], ['whatsapp', 'WhatsApp'], ['email', 'Email'], ['city', 'Kota'], ['age_range', 'Usia'],
  ['occupation', 'Kesibukan'], ['platforms', 'Platform'], ['handle', 'Username'], ['experience', 'Pengalaman'], ['source', 'Sumber'], ['question', 'Pertanyaan'],
];
const cell = (v: unknown) => (Array.isArray(v) ? v.join(', ') : v == null ? '' : String(v));

function csv(rows: WebinarReg[]) {
  const esc = (v: string) => (/[",\n]/.test(v) ? `"${v.replace(/"/g, '""')}"` : v);
  const body = [COLS.map((c) => c[1]).join(','), ...rows.map((r) => COLS.map(([k]) => esc(cell(r[k]))).join(','))].join('\n');
  const a = document.createElement('a');
  a.href = URL.createObjectURL(new Blob(['﻿' + body], { type: 'text/csv;charset=utf-8' }));
  a.download = `webinar-${new Date().toISOString().slice(0, 10)}.csv`;
  a.click();
  URL.revokeObjectURL(a.href);
}

export function Webinar() {
  const list = useLoad(listWebinarRegs, []);
  const rows = list.data ?? [];
  return (
    <>
      <div className="page-head">
        <div><h1>Webinar</h1><p className="sub">Pendaftar dari halaman /webinar di website · {rows.length} orang</p></div>
        <div className="actions"><button className="btn secondary" onClick={() => list.reload()}>Muat ulang</button><button className="btn" disabled={!rows.length} onClick={() => csv(rows)}>Download CSV</button></div>
      </div>
      {list.error ? <div className="notice error">{list.error}</div> : null}
      {list.data && !rows.length ? <div className="empty">Belum ada pendaftar.</div> : null}
      {rows.length ? (
        <table>
          <thead><tr>{COLS.map(([k, l]) => <th key={k}>{l}</th>)}</tr></thead>
          <tbody>{rows.map((r) => (
            <tr key={r.id}>{COLS.map(([k]) => (
              <td key={k}>{k === 'created_at' ? dt(r.created_at) : k === 'whatsapp' ? <a href={`https://wa.me/${r.whatsapp.replace(/[^0-9]/g, '')}`} target="_blank" rel="noopener">{r.whatsapp}</a> : cell(r[k])}</td>
            ))}</tr>
          ))}</tbody>
        </table>
      ) : null}
    </>
  );
}
