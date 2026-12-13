import { CalendarDays, ChevronDown, LogOut, Menu, TicketCheck, UserRound, X } from 'lucide-react';
import { useState } from 'react';
import { Link, NavLink } from 'react-router-dom';
import { useAuth } from '../context/AuthContext.jsx';

export default function Navbar() {
  const { user, logout } = useAuth();
  const [menuOpen, setMenuOpen] = useState(false);
  const [mobileOpen, setMobileOpen] = useState(false);
  return (
    <header className="topbar">
      <div className="topbar__inner">
        <button className="mobile-menu-button" type="button" aria-label={mobileOpen ? 'Close navigation' : 'Open navigation'} aria-expanded={mobileOpen} onClick={() => setMobileOpen((open) => !open)}>{mobileOpen ? <X className="size-5" /> : <Menu className="size-5" />}</button>
        <Link className="brand-lockup brand-lockup--light" to="/dashboard"><span className="brand-mark"><TicketCheck className="size-5" /></span><span>EventHub</span></Link>
        <nav className="topbar__links" aria-label="Main navigation">
          <NavLink to="/dashboard"><CalendarDays className="size-4" />Discover events</NavLink>
          <NavLink to="/my-bookings"><TicketCheck className="size-4" />My bookings</NavLink>
          {user?.role === 'ADMIN' && <NavLink to="/admin"><UserRound className="size-4" />Admin</NavLink>}
        </nav>
        {mobileOpen && <nav className="mobile-nav" aria-label="Mobile navigation"><NavLink to="/dashboard" onClick={() => setMobileOpen(false)}><CalendarDays className="size-4" />Discover events</NavLink><NavLink to="/my-bookings" onClick={() => setMobileOpen(false)}><TicketCheck className="size-4" />My bookings</NavLink>{user?.role === 'ADMIN' && <NavLink to="/admin" onClick={() => setMobileOpen(false)}><UserRound className="size-4" />Admin workspace</NavLink>}</nav>}
        <div className="relative ml-auto">
          <button type="button" className="profile-trigger" aria-expanded={menuOpen} onClick={() => setMenuOpen((open) => !open)}>
            <span className="profile-avatar">{(user?.full_name || user?.email || 'E').slice(0, 1).toUpperCase()}</span>
            <span className="hidden text-left sm:block"><strong>{user?.full_name || 'Event lover'}</strong><small>{user?.role === 'ADMIN' ? 'Administrator' : 'EventHub member'}</small></span>
            <ChevronDown className="hidden size-4 text-slate-400 sm:block" />
          </button>
          {menuOpen && <div className="profile-menu"><Link to="/my-bookings" onClick={() => setMenuOpen(false)}><TicketCheck className="size-4" />My bookings</Link><button onClick={logout}><LogOut className="size-4" />Sign out</button></div>}
        </div>
      </div>
      {menuOpen && <button className="profile-scrim" aria-label="Close profile menu" onClick={() => setMenuOpen(false)} />}
    </header>
  );
}
