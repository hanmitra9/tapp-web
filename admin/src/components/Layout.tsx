import { useEffect } from 'react';
import { NavLink, Outlet } from 'react-router-dom';
import { useAdmin } from '../auth';
import { countNewMeetings, fetchCounts } from '../lib/api';
import { useLoad } from '../lib/useLoad';

export function Layout() {
  const { admin, signOut } = useAdmin();
  const counts = useLoad(fetchCounts, []);
  const meetings = useLoad(countNewMeetings, []);
  const c = counts.data;
  // On a phone the detail panel sits under the list: bring it into view when an item is picked.
  useEffect(() => {
    const onClick = (e: MouseEvent) => {
      if (window.innerWidth > 820 || !(e.target as Element | null)?.closest?.('.list-item')) return;
      setTimeout(() => document.querySelector('.detail')?.scrollIntoView({ behavior: 'smooth', block: 'start' }), 60);
    };
    document.addEventListener('click', onClick);
    return () => document.removeEventListener('click', onClick);
  }, []);
  const I = ({ d }: { d: string }) => <svg className="ic" viewBox="0 0 24 24" aria-hidden="true"><path d={d} /></svg>;
  const Count = ({ n }: { n: number | undefined }) => (n ? <span className="count">{n}</span> : null);
  return (
    <div className="shell">
      <nav className="nav" aria-label="Navigasi admin">
        <div className="nav-brand"><img src={`${import.meta.env.BASE_URL}favicon.svg`} alt="" /><span>TAPP</span><em>Admin</em></div>
        <div className="nav-group">Operasional</div>
        <NavLink to="/" end><I d={IC.home} />Ringkasan</NavLink>
        <NavLink to="/submissions"><I d={IC.clip} />Submission <Count n={c ? c.pending_review + c.flagged : undefined} /></NavLink>
        <NavLink to="/brief"><I d={IC.check} />Laporan brief</NavLink>
        <NavLink to="/creators"><I d={IC.users} />Kreator</NavLink>
        <NavLink to="/connections"><I d={IC.link} />Koneksi akun</NavLink>
        <NavLink to="/disputes"><I d={IC.flag} />Keberatan <Count n={c?.disputes_open} /></NavLink>
        <NavLink to="/support"><I d={IC.chat} />Support <Count n={c?.tickets_open} /></NavLink>
        <div className="nav-group">Uang</div>
        <NavLink to="/payouts"><I d={IC.send} />Pembayaran <Count n={c?.payouts_open} /></NavLink>
        <NavLink to="/finance"><I d={IC.wallet} />Keuangan</NavLink>
        <div className="nav-group">Bisnis</div>
        <NavLink to="/campaigns"><I d={IC.target} />Campaign <Count n={c?.campaigns_pending} /></NavLink>
        <NavLink to="/brands"><I d={IC.brief} />Brand</NavLink>
        <NavLink to="/meetings"><I d={IC.cal} />Meeting <Count n={meetings.data ?? undefined} /></NavLink>
        <div className="nav-group">Komunitas</div>
        <NavLink to="/webinar"><I d={IC.play} />Webinar</NavLink>
        <NavLink to="/announcements"><I d={IC.mega} />Pengumuman</NavLink>
        <div className="nav-group">Sistem</div>
        <NavLink to="/traffic"><I d={IC.chart} />Traffic website</NavLink>
        <NavLink to="/errors"><I d={IC.alert} />Error log</NavLink>
        <NavLink to="/blacklist"><I d={IC.ban} />Blacklist</NavLink>
        <NavLink to="/audit"><I d={IC.list} />Audit log</NavLink>
        <div className="nav-foot">
          <span className="who"><b>{(admin.name ?? admin.email ?? '?').trim().charAt(0).toUpperCase()}</b><span>{admin.name ?? admin.email}</span></span>
          <button className="btn secondary" onClick={signOut}>Keluar</button>
        </div>
      </nav>
      <main className="main"><Outlet context={{ refreshCounts: () => { counts.reload(); meetings.reload(); } }} /></main>
    </div>
  );
}

// Line icons (24px grid, stroke drawn by CSS).
const IC = {
  chart: 'M4 20V10M10 20V4M16 20v-7M22 20H2',
  alert: 'M12 3l10 18H2zM12 10v5M12 18v.01',
  home: 'M3 11l9-7 9 7v9a1 1 0 0 1-1 1h-5v-6h-6v6H4a1 1 0 0 1-1-1z',
  clip: 'M4 5h16v14H4zM10 9l5 3-5 3z',
  users: 'M16 20v-1.5a3.5 3.5 0 0 0-3.5-3.5h-5A3.5 3.5 0 0 0 4 18.5V20M10 11a3.5 3.5 0 1 0 0-7 3.5 3.5 0 0 0 0 7M20 20v-1.5a3.5 3.5 0 0 0-2.5-3.35M15.5 4.2a3.5 3.5 0 0 1 0 6.6',
  link: 'M10 14a4 4 0 0 0 5.66 0l3-3a4 4 0 0 0-5.66-5.66l-1 1M14 10a4 4 0 0 0-5.66 0l-3 3a4 4 0 0 0 5.66 5.66l1-1',
  flag: 'M5 21V4M5 4h11l-2 4 2 4H5',
  chat: 'M4 5h16v11H9l-5 4z',
  send: 'M21 3L10 14M21 3l-7 18-4-7-7-4z',
  wallet: 'M3 7h17v12H3zM3 7l13-3v3M16 13h2',
  target: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18M12 16a4 4 0 1 0 0-8 4 4 0 0 0 0 8M12 12h.01',
  brief: 'M3 8h18v11H3zM9 8V5h6v3M3 13h18',
  cal: 'M4 6h16v14H4zM4 10h16M8 3v4M16 3v4',
  play: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18M10 9l5 3-5 3z',
  mega: 'M4 10v4h3l7 4V6L7 10zM17 9a4 4 0 0 1 0 6',
  ban: 'M12 21a9 9 0 1 0 0-18 9 9 0 0 0 0 18M5.6 5.6l12.8 12.8',
  list: 'M9 6h11M9 12h11M9 18h11M4 6h.01M4 12h.01M4 18h.01',
  check: 'M9 5H5v15h14V5h-4M9 3h6v4H9zM8.5 13.5l2.5 2.5 4.5-5',
};
