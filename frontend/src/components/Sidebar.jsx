import { CalendarDays, LayoutDashboard, TicketCheck, X } from 'lucide-react';
import { NavLink } from 'react-router-dom';

const links = [
  { to: '/admin', label: 'Overview', icon: LayoutDashboard, end: true },
  { to: '/admin/events', label: 'Event management', icon: CalendarDays },
];

export default function Sidebar({ open = false, onClose }) {
  return (
    <>
      <button className={`sidebar-scrim ${open ? 'sidebar-scrim--open' : ''}`} onClick={onClose} aria-label="Close admin navigation" />
      <aside className={`admin-sidebar ${open ? 'admin-sidebar--open' : ''}`}>
        <div className="admin-sidebar__brand"><span className="brand-mark"><TicketCheck className="size-5" /></span><span>EventHub <small>ADMIN</small></span><button aria-label="Close admin navigation" className="ml-auto lg:hidden" onClick={onClose}><X className="size-5" /></button></div>
        <p className="admin-sidebar__label">WORKSPACE</p>
        <nav className="admin-sidebar__nav" aria-label="Admin navigation">
          {links.map(({ to, label, icon: Icon, end }) => <NavLink key={to} to={to} end={end} onClick={onClose}><Icon aria-hidden="true" className="size-4" />{label}</NavLink>)}
        </nav>
        <div className="admin-sidebar__footer"><span className="size-2 rounded-full bg-emerald-400" /> EventHub admin workspace</div>
      </aside>
    </>
  );
}
