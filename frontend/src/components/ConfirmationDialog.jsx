import { AlertTriangle } from 'lucide-react';

export default function ConfirmationDialog({ title, message, confirmLabel = 'Confirm', onConfirm, onCancel, loading = false, danger = true }) {
  return (
    <div className="modal-backdrop" role="presentation" onMouseDown={(event) => { if (event.target === event.currentTarget) onCancel(); }}>
      <section className="modal-panel max-w-md" role="alertdialog" aria-modal="true" aria-labelledby="confirm-title" aria-describedby="confirm-message">
        <span className="dialog-icon"><AlertTriangle aria-hidden="true" className="size-5" /></span>
        <h2 id="confirm-title" className="mt-4 text-xl font-bold text-slate-950">{title}</h2>
        <p id="confirm-message" className="mt-2 text-sm leading-6 text-slate-600">{message}</p>
        <div className="mt-6 flex flex-col-reverse justify-end gap-2 sm:flex-row">
          <button type="button" className="button-secondary justify-center" onClick={onCancel} disabled={loading}>Keep it</button>
          <button type="button" className={danger ? 'button-danger justify-center' : 'button-primary justify-center'} onClick={onConfirm} disabled={loading}>{loading ? 'Working…' : confirmLabel}</button>
        </div>
      </section>
    </div>
  );
}
