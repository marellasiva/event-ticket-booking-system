export default function LoadingSpinner({ label = 'Loading', fullPage = false }) {
  return <div className={`loading-state ${fullPage ? 'loading-state--page' : ''}`} role="status" aria-label={label}><span className="spinner" aria-hidden="true" /><span>{label}</span></div>;
}
