import { useEffect, useMemo, useState } from 'react';
import { ArrowRight, CalendarDays, CircleDollarSign, Plus, Ticket, UsersRound } from 'lucide-react';
import { Link } from 'react-router-dom';
import { useNavigate } from 'react-router-dom';
import ErrorMessage from '../components/ErrorMessage.jsx';
import EventManagementTable from '../components/EventManagementTable.jsx';
import LoadingSpinner from '../components/LoadingSpinner.jsx';
import StatusBadge from '../components/StatusBadge.jsx';
import AdminLayout from '../layouts/AdminLayout.jsx';
import { getErrorMessage } from '../services/apiClient.js';
import { getUpcomingEvents } from '../services/eventService.js';

const money = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR', maximumFractionDigits: 0 });

export default function AdminDashboardPage() {
  const navigate = useNavigate();
  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  useEffect(() => {
    getUpcomingEvents().then(setEvents).catch((requestError) => setError(getErrorMessage(requestError, 'Dashboard data could not be loaded.'))).finally(() => setLoading(false));
  }, []);
  const stats = useMemo(() => ({
    upcoming: events.length,
    seats: events.reduce((total, event) => total + event.available_seats, 0),
    soldOut: events.filter((event) => event.available_seats === 0).length,
    categories: new Set(events.map((event) => event.category)).size,
  }), [events]);
  const cards = [
    { label: 'Upcoming events', value: stats.upcoming, icon: CalendarDays, tone: 'indigo' },
    { label: 'Available seats', value: stats.seats.toLocaleString('en-IN'), icon: Ticket, tone: 'violet' },
    { label: 'Sold-out events', value: stats.soldOut, icon: UsersRound, tone: 'rose' },
    { label: 'Categories', value: stats.categories, icon: CircleDollarSign, tone: 'emerald' },
  ];
  return <AdminLayout><div className="admin-page-heading"><div><p className="eyebrow">EVENTHUB CONTROL ROOM</p><h1>Overview</h1><p>Your upcoming event operations at a glance.</p></div><Link className="button-primary" to="/admin/events"><Plus className="size-4" />Manage events</Link></div>
    {loading ? <LoadingSpinner label="Loading live statistics…" /> : error ? <ErrorMessage message={error} onRetry={() => window.location.reload()} /> : <>
      <section className="stats-grid" aria-label="Event statistics">{cards.map(({ label, value, icon: Icon, tone }) => <article className="stat-card" key={label}><span className={`stat-card__icon stat-card__icon--${tone}`}><Icon className="size-5" /></span><p>{label}</p><strong>{value}</strong><small>Based on upcoming event inventory</small></article>)}</section>
      <section className="admin-panel mt-7"><div className="admin-panel__header"><div><h2>Next on the calendar</h2><p>Live upcoming events from your EventHub database.</p></div><Link className="text-link" to="/admin/events">All events <ArrowRight className="size-4" /></Link></div>
        {events.length ? <EventManagementTable events={events.slice(0, 5)} onEdit={() => navigate('/admin/events')} onDelete={() => navigate('/admin/events')} onAddSeats={() => navigate('/admin/events')} /> : <div className="table-empty"><CalendarDays className="mx-auto size-7 text-slate-400" /><h3>No upcoming events</h3><p>Create your first event to populate the dashboard.</p><Link className="button-primary mt-4" to="/admin/events">Add an event</Link></div>}
      </section>
      <p className="mt-3 text-xs text-slate-500"><StatusBadge status="upcoming" /> Sold-out and started events are kept visible in management views when returned by the API.</p>
    </>}
  </AdminLayout>;
}
