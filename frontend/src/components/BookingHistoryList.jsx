import { CalendarDays, MapPin, Ticket } from 'lucide-react';
import EmptyState from './EmptyState.jsx';
import StatusBadge from './StatusBadge.jsx';

const dateFormatter = new Intl.DateTimeFormat('en-IN', { dateStyle: 'medium', timeStyle: 'short' });
const inr = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' });

export default function BookingHistoryList({ bookings, onCancel }) {
  if (!bookings.length) return <EmptyState title="No bookings yet" description="Your next experience is waiting to be discovered." />;
  return (
    <div className="space-y-4">
      {bookings.map((booking) => (
        <article className="booking-row" key={booking.id}>
          <div className="booking-row__body">
            <div className="flex flex-wrap items-center gap-2"><h2 className="text-lg font-semibold text-slate-950">{booking.event.name}</h2><StatusBadge status={booking.status} /></div>
            <p className="mt-1 font-mono text-xs text-slate-500">{booking.event.event_code} · Booking #{booking.id}</p>
            <div className="mt-4 grid gap-2 text-sm text-slate-600 sm:grid-cols-2">
              <span className="inline-flex items-center gap-2"><MapPin className="size-4 text-slate-400" />{booking.event.venue}</span>
              <span className="inline-flex items-center gap-2"><CalendarDays className="size-4 text-slate-400" />{dateFormatter.format(new Date(booking.event.starts_at))}</span>
              <span className="inline-flex items-center gap-2"><Ticket className="size-4 text-slate-400" />{booking.ticket_quantity} {booking.ticket_quantity === 1 ? 'ticket' : 'tickets'} · {booking.event.category}</span>
              <span className="font-semibold text-slate-900">Original total · {inr.format(Number(booking.total_price))}</span>
            </div>
            <p className="mt-3 text-xs text-slate-500">Booked {dateFormatter.format(new Date(booking.created_at))}</p>
          </div>
          <button className="button-danger mt-4 shrink-0 sm:mt-0" type="button" disabled={!booking.can_cancel || booking.status !== 'confirmed'} onClick={() => onCancel?.(booking)} aria-label={booking.status === 'cancelled' ? 'Cancelled' : `Cancel booking ${booking.id}`}>
            {booking.status === 'cancelled' ? 'Cancelled' : booking.can_cancel ? 'Cancel booking' : 'Event started'}
          </button>
        </article>
      ))}
    </div>
  );
}
