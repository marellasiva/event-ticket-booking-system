import { CalendarDays, Minus, Plus, Ticket, X } from 'lucide-react';
import { useState } from 'react';

const inr = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' });
const dateFormatter = new Intl.DateTimeFormat('en-IN', { dateStyle: 'medium', timeStyle: 'short' });

export default function BookingModal({ event, onClose, onConfirm, loading = false }) {
  const [quantity, setQuantity] = useState(1);
  const [error, setError] = useState('');
  const soldOut = event.available_seats <= 0;
  const invalid = !Number.isInteger(quantity) || quantity < 1 || quantity > event.available_seats;
  const total = (Number(event.ticket_price) * quantity).toFixed(2);

  const changeQuantity = (value) => {
    const parsed = Number(value);
    setQuantity(parsed);
    if (!Number.isInteger(parsed) || parsed < 1) setError('Choose at least 1 ticket.');
    else if (parsed > event.available_seats) setError(`Only ${event.available_seats} seats are available.`);
    else setError('');
  };

  return (
    <div className="modal-backdrop" role="presentation" onMouseDown={(e) => { if (e.target === e.currentTarget) onClose(); }}>
      <section className="modal-panel" role="dialog" aria-modal="true" aria-labelledby="booking-title">
        <div className="flex items-start justify-between gap-4">
          <div>
            <p className="text-xs font-semibold uppercase tracking-[0.16em] text-indigo-600">Secure your place</p>
            <h2 id="booking-title" className="mt-1 text-xl font-bold tracking-tight text-slate-950">Book tickets</h2>
          </div>
          <button className="icon-button" aria-label="Close booking dialog" onClick={onClose}><X className="size-5" /></button>
        </div>
        <div className="mt-5 rounded-xl bg-slate-50 p-4">
          <p className="font-semibold text-slate-950">{event.name}</p>
          <p className="mt-1 text-sm text-slate-600">{event.venue} · {event.category}</p>
          <p className="mt-2 flex items-center gap-2 text-sm text-slate-500"><CalendarDays className="size-4" />{dateFormatter.format(new Date(event.starts_at))}</p>
          <p className="mt-2 flex items-center gap-2 text-sm text-slate-500"><Ticket className="size-4" />{event.available_seats} seats available</p>
        </div>
        <div className="mt-5 flex items-center justify-between">
          <div><p className="text-sm font-semibold text-slate-800">Tickets</p><p className="mt-1 text-xs text-slate-500">{inr.format(Number(event.ticket_price))} each</p></div>
          <div className="flex items-center gap-3">
            <button type="button" className="quantity-button" aria-label="Decrease tickets" disabled={quantity <= 1 || soldOut} onClick={() => changeQuantity(quantity - 1)}><Minus className="size-4" /></button>
            <input id="ticket-quantity" aria-label="Ticket quantity" className="quantity-input" type="number" min="1" max={event.available_seats} step="1" value={soldOut ? 0 : quantity} disabled={soldOut} onChange={(e) => changeQuantity(Number(e.target.value))} />
            <button type="button" className="quantity-button" aria-label="Increase tickets" disabled={quantity >= event.available_seats || soldOut} onClick={() => changeQuantity(quantity + 1)}><Plus className="size-4" /></button>
          </div>
        </div>
        {soldOut && <p className="mt-3 text-sm text-rose-700" role="alert">This event is sold out.</p>}
        {!soldOut && error && <p className="mt-3 text-sm text-rose-700" role="alert">{error}</p>}
        <div className="mt-5 flex items-center justify-between border-t border-slate-200 pt-4"><span className="text-sm font-medium text-slate-600">Total · {quantity} {quantity === 1 ? 'ticket' : 'tickets'}</span><strong className="text-xl text-slate-950">{inr.format(Number(total))}</strong></div>
        <div className="mt-5 flex flex-col-reverse gap-2 sm:flex-row sm:justify-end">
          <button className="button-secondary justify-center" type="button" onClick={onClose}>Cancel</button>
          <button className="button-primary justify-center" type="button" disabled={soldOut || invalid || loading} onClick={() => onConfirm(quantity)}>{loading ? 'Booking…' : 'Confirm booking'}</button>
        </div>
      </section>
    </div>
  );
}
