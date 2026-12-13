import { useState } from 'react';
import { X } from 'lucide-react';

export default function AddSeatsModal({ event, onSubmit, onClose, loading = false }) {
  const [seats, setSeats] = useState('');
  const [error, setError] = useState('');
  const submit = (e) => {
    e.preventDefault();
    const count = Number(seats);
    if (!Number.isInteger(count) || count < 1) return setError('Enter a positive whole number of seats.');
    setError('');
    onSubmit(count);
  };
  return <div className="modal-backdrop" role="presentation" onMouseDown={(e) => { if (e.target === e.currentTarget) onClose(); }}><section className="modal-panel max-w-md" role="dialog" aria-modal="true" aria-labelledby="seats-title"><div className="flex justify-between"><div><p className="eyebrow">INVENTORY</p><h2 id="seats-title" className="mt-1 text-xl font-bold">Add seats</h2><p className="mt-1 text-sm text-slate-600">{event.name} · currently {event.available_seats} seats</p></div><button className="icon-button" aria-label="Close add seats" onClick={onClose}><X className="size-5" /></button></div><form className="mt-5 space-y-4" onSubmit={submit} noValidate><label className="field-label">Seats to add<input className="input-control" type="number" min="1" step="1" value={seats} onChange={(e) => setSeats(e.target.value)} autoFocus aria-required="true" /></label>{error && <p className="form-error" role="alert">{error}</p>}<div className="flex justify-end gap-2"><button className="button-secondary" type="button" onClick={onClose}>Cancel</button><button className="button-primary" type="submit" disabled={loading}>{loading ? 'Updating…' : 'Add seats'}</button></div></form></section></div>;
}
