import { CalendarDays, MapPin, Ticket } from 'lucide-react';

const dateFormatter = new Intl.DateTimeFormat('en-IN', {
  dateStyle: 'medium',
  timeStyle: 'short',
});
const inr = new Intl.NumberFormat('en-IN', { style: 'currency', currency: 'INR' });

export default function EventCard({ event, onBook }) {
  const started = new Date(event.starts_at).getTime() <= Date.now();
  const soldOut = event.available_seats <= 0;
  const unavailable = started || soldOut;

  return (
    <article className="event-card group flex h-full flex-col overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm transition duration-200 hover:-translate-y-0.5 hover:border-indigo-200 hover:shadow-lg hover:shadow-indigo-950/5">
      <div className="event-card__art relative flex h-36 items-end overflow-hidden bg-indigo-50 px-5 pb-4">
        <div className="event-card__orb event-card__orb--one" />
        <div className="event-card__orb event-card__orb--two" />
        <span className="relative z-10 rounded-full border border-white/80 bg-white/90 px-3 py-1 text-xs font-semibold text-indigo-800 shadow-sm">
          {event.category}
        </span>
        <span className="relative z-10 ml-auto rounded-lg bg-slate-950/80 px-2.5 py-1.5 font-mono text-[11px] font-medium tracking-wide text-white">
          {event.event_code}
        </span>
      </div>
      <div className="flex flex-1 flex-col p-5">
        <div className="flex-1">
          <h3 className="text-lg font-semibold leading-snug tracking-tight text-slate-950">{event.name}</h3>
          <p className="mt-3 flex items-center gap-2 text-sm text-slate-600">
            <MapPin aria-hidden="true" className="size-4 shrink-0 text-slate-400" />
            <span>{event.venue}</span>
          </p>
          <p className="mt-2 flex items-center gap-2 text-sm text-slate-600">
            <CalendarDays aria-hidden="true" className="size-4 shrink-0 text-slate-400" />
            <time dateTime={event.starts_at}>{dateFormatter.format(new Date(event.starts_at))}</time>
          </p>
        </div>
        <div className="mt-5 flex items-end justify-between border-t border-slate-100 pt-4">
          <div>
            <p className="text-xs font-medium text-slate-500">Ticket price</p>
            <p className="mt-0.5 text-lg font-bold text-slate-950">{inr.format(Number(event.ticket_price))}</p>
          </div>
          <div className="text-right">
            <p className={`mb-1 text-xs font-semibold ${soldOut ? 'text-rose-600' : started ? 'text-slate-500' : 'text-emerald-700'}`}>
              {soldOut ? 'Sold out' : started ? 'Event started' : `${event.available_seats} seats left`}
            </p>
            <span className="inline-flex items-center gap-1 text-xs text-slate-500">
              <Ticket aria-hidden="true" className="size-3.5" /> Limited seats
            </span>
          </div>
        </div>
        <button
          className="button-primary mt-4 w-full"
          type="button"
          disabled={unavailable}
          onClick={() => onBook?.(event)}
          aria-label={`Book now for ${event.name}`}
        >
          Book now
        </button>
      </div>
    </article>
  );
}
