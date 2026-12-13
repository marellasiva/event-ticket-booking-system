import { useEffect, useState } from 'react';
import { X } from 'lucide-react';

const empty = { event_code: '', name: '', venue: '', category: '', starts_at: '', ticket_price: '', available_seats: '' };
const categories = ['Concert', 'Music', 'Arts', 'Theatre', 'Sports', 'Food', 'Comedy', 'Festival', 'Other'];

function toLocalDateTime(value) {
  if (!value) return '';
  const date = new Date(value);
  return new Date(date.getTime() - date.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
}

export default function AdminEventForm({ event, onSubmit, onClose, loading = false }) {
  const editing = Boolean(event);
  const [values, setValues] = useState(empty);
  const [error, setError] = useState('');
  useEffect(() => {
    if (event) setValues({ ...empty, ...event, starts_at: toLocalDateTime(event.starts_at), ticket_price: String(event.ticket_price), available_seats: String(event.available_seats) });
    else setValues(empty);
  }, [event]);
  const update = (key) => (e) => setValues((current) => ({ ...current, [key]: e.target.value }));

  const submit = (e) => {
    e.preventDefault();
    setError('');
    const price = Number(values.ticket_price);
    const seats = Number(values.available_seats);
    if (!values.event_code.trim()) return setError('Event code is required.');
    if (!values.name.trim() || !values.venue.trim() || !values.category || !values.starts_at) return setError('Complete all event details.');
    if (!Number.isFinite(price) || price < 0 || !/^\d+(\.\d{1,2})?$/.test(values.ticket_price)) return setError('Enter a non-negative price with up to 2 decimal places.');
    if (!Number.isInteger(seats) || seats < 0) return setError('Available seats must be a whole number of 0 or more.');
    const payload = {
      name: values.name.trim(), venue: values.venue.trim(), category: values.category,
      event_code: values.event_code.trim().toUpperCase(),
      starts_at: new Date(values.starts_at).toISOString(), ticket_price: price.toFixed(2), available_seats: seats,
    };
    onSubmit(payload);
  };

  return (
    <div className="modal-backdrop" role="presentation" onMouseDown={(e) => { if (e.target === e.currentTarget) onClose(); }}>
      <section className="modal-panel modal-panel--wide" role="dialog" aria-modal="true" aria-labelledby="event-form-title">
        <div className="flex items-start justify-between"><div><p className="eyebrow">EVENT DETAILS</p><h2 id="event-form-title" className="mt-1 text-xl font-bold text-slate-950">{editing ? 'Edit event' : 'Add an event'}</h2></div><button className="icon-button" aria-label="Close event form" onClick={onClose}><X className="size-5" /></button></div>
        <form className="mt-5 grid gap-4 sm:grid-cols-2" onSubmit={submit} noValidate>
          <label className="field-label sm:col-span-2">Event code<input className="input-control" value={values.event_code} onChange={update('event_code')} placeholder="EVT-2028-001" aria-required="true" /></label>
          <label className="field-label sm:col-span-2">Event name<input className="input-control" value={values.name} onChange={update('name')} placeholder="Event name" aria-required="true" /></label>
          <label className="field-label">Venue<input className="input-control" value={values.venue} onChange={update('venue')} placeholder="Venue" aria-required="true" /></label>
          <label className="field-label">Category<select className="input-control" value={values.category} onChange={update('category')} aria-required="true"><option value="">Choose category</option>{categories.map((category) => <option key={category}>{category}</option>)}</select></label>
          <label className="field-label">Date and time<input className="input-control" type="datetime-local" value={values.starts_at} onChange={update('starts_at')} aria-required="true" /></label>
          <label className="field-label">Ticket price (₹)<input className="input-control" type="number" min="0" step="0.01" value={values.ticket_price} onChange={update('ticket_price')} aria-required="true" /></label>
          <label className="field-label">Available seats<input className="input-control" type="number" min="0" step="1" value={values.available_seats} onChange={update('available_seats')} aria-required="true" /></label>
          {error && <p className="form-error sm:col-span-2" role="alert">{error}</p>}
          <div className="flex flex-col-reverse gap-2 sm:col-span-2 sm:flex-row sm:justify-end"><button className="button-secondary justify-center" type="button" onClick={onClose}>Cancel</button><button className="button-primary justify-center" type="submit" disabled={loading}>{loading ? 'Saving…' : editing ? 'Save changes' : 'Create event'}</button></div>
        </form>
      </section>
    </div>
  );
}
