import { Filter, RotateCcw, Search } from 'lucide-react';
import { useState } from 'react';

const initial = {
  name: '',
  venue: '',
  category: '',
  start_date: '',
  end_date: '',
  min_price: '',
  max_price: '',
};

export default function SearchFilters({ onApply, onClear, resultCount }) {
  const [values, setValues] = useState(initial);
  const update = (key) => (event) => setValues((current) => ({ ...current, [key]: event.target.value }));
  const submit = (event) => {
    event.preventDefault();
    onApply(Object.fromEntries(Object.entries(values).filter(([, value]) => value.trim() !== '')));
  };
  const clear = () => {
    setValues(initial);
    onClear?.();
  };

  return (
    <form className="filter-panel rounded-2xl border border-slate-200 bg-white p-4 shadow-sm sm:p-5" onSubmit={submit}>
      <div className="flex flex-wrap items-center justify-between gap-3">
        <div className="flex items-center gap-2 text-sm font-semibold text-slate-900">
          <Filter aria-hidden="true" className="size-4 text-indigo-600" /> Search and filters
        </div>
        <span className="text-xs font-medium text-slate-500">{resultCount} {resultCount === 1 ? 'event' : 'events'}</span>
      </div>
      <div className="mt-4 grid gap-3 sm:grid-cols-2 lg:grid-cols-4">
        <label className="field-label sm:col-span-2 lg:col-span-2">
          Event name
          <span className="input-icon-wrap"><Search aria-hidden="true" className="size-4" /><input className="input-control pl-10" value={values.name} onChange={update('name')} placeholder="Try ‘live music’" /></span>
        </label>
        <label className="field-label">
          Venue
          <input className="input-control" value={values.venue} onChange={update('venue')} placeholder="Search venue" />
        </label>
        <label className="field-label">
          Category
          <select className="input-control" value={values.category} onChange={update('category')}>
            <option value="">All categories</option>
            {['Concert', 'Music', 'Technology', 'Cricket', 'Cultural', 'Theatre', 'Workshop', 'Arts', 'Sports', 'Food', 'Comedy', 'Festival', 'Other'].map((category) => <option key={category} value={category}>{category}</option>)}
          </select>
        </label>
        <label className="field-label">
          Start date
          <input className="input-control" type="date" value={values.start_date} onChange={update('start_date')} />
        </label>
        <label className="field-label">
          End date
          <input className="input-control" type="date" value={values.end_date} onChange={update('end_date')} />
        </label>
        <label className="field-label">
          Minimum price (₹)
          <input className="input-control" type="number" min="0" step="0.01" value={values.min_price} onChange={update('min_price')} placeholder="0" />
        </label>
        <label className="field-label">
          Maximum price (₹)
          <input className="input-control" type="number" min="0" step="0.01" value={values.max_price} onChange={update('max_price')} placeholder="Any" />
        </label>
      </div>
      <div className="mt-4 flex flex-wrap justify-end gap-2">
        <button className="button-secondary" type="button" onClick={clear}><RotateCcw aria-hidden="true" className="size-4" /> Clear filters</button>
        <button className="button-primary" type="submit"><Search aria-hidden="true" className="size-4" /> Apply filters</button>
      </div>
    </form>
  );
}
