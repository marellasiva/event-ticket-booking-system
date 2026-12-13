import { useState } from 'react';
import { LogOut, Menu } from 'lucide-react';
import { Link } from 'react-router-dom';
import Sidebar from '../components/Sidebar.jsx';
import { useAuth } from '../context/AuthContext.jsx';

export default function AdminLayout({ children }) {
  const [open, setOpen] = useState(false);
  const { logout } = useAuth();
  return <div className="admin-shell"><Sidebar open={open} onClose={() => setOpen(false)} /><div className="admin-main"><header className="admin-topbar"><button className="mobile-menu-button !flex lg:!hidden" aria-label="Open admin navigation" onClick={() => setOpen(true)}><Menu className="size-5" /></button><div className="min-w-0"><p className="eyebrow">EVENTHUB CONTROL ROOM</p><p className="truncate text-sm font-semibold text-slate-800">Manage your experiences</p></div><div className="ml-auto flex items-center gap-2"><Link className="button-secondary hidden sm:inline-flex" to="/dashboard">View site</Link><button className="button-secondary" onClick={logout}><LogOut className="size-4" /><span className="hidden sm:inline">Sign out</span></button></div></header><main id="main-content" className="admin-content">{children}</main></div></div>;
}
