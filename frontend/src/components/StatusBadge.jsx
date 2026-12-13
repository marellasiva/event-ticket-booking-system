const labels = { confirmed: 'Confirmed', cancelled: 'Cancelled', upcoming: 'Upcoming', soldOut: 'Sold out', started: 'Started' };

export default function StatusBadge({ status }) {
  const normalized = String(status || '').toLowerCase();
  return <span className={`status-badge status-badge--${normalized}`}>{labels[status] || labels[normalized] || status}</span>;
}
