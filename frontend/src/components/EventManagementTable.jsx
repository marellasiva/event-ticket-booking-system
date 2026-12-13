import { CalendarDays, Pencil, Plus, Trash2 } from 'lucide-react';
import StatusBadge from './StatusBadge.jsx';

const dateFormatter = new Intl.DateTimeFormat('en-IN', { dateStyle: 'medium', timeStyle: 'short' });
const inr = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' });

export default function EventManagementTable({ events, onEdit, onDelete, onAddSeats }) {
  if (!events.length) return <div className="table-empty"><CalendarDays className="mx-auto size-7 text-slate-400" /><h3>No events found</h3><p>Create an event to start managing your calendar.</p></div>;
  return <div className="table-scroll"><table className="management-table"><thead><tr><th>Event</th><th>Venue / category</th><th>Date & time</th><th>Price</th><th>Seats</th><th>Status</th><th><span className="sr-only">Actions</span></th></tr></thead><tbody>
    {events.map((event) => {
      const started = new Date(event.starts_at).getTime() <= Date.now();
      const soldOut = event.available_seats === 0;
      return <tr key={event.id}>
        <td><strong>{event.name}</strong><small>{event.event_code}</small></td>
        <td><span>{event.venue}</span><small>{event.category}</small></td>
        <td>{dateFormatter.format(new Date(event.starts_at))}</td>
        <td className="font-semibold">{inr.format(Number(event.ticket_price))}</td>
        <td>{event.available_seats.toLocaleString('en-IN')}</td>
        <td><StatusBadge status={started ? 'started' : soldOut ? 'soldOut' : 'upcoming'} /></td>
        <td><div className="table-actions"><button className="icon-button" aria-label={`Add seats to ${event.name}`} onClick={() => onAddSeats(event)}><Plus className="size-4" /></button><button className="icon-button" aria-label={`Edit ${event.name}`} onClick={() => onEdit(event)}><Pencil className="size-4" /></button><button className="icon-button icon-button--danger" aria-label={`Delete ${event.name}`} onClick={() => onDelete(event)}><Trash2 className="size-4" /></button></div></td>
      </tr>;
    })}
  </tbody></table></div>;
}
