import { CalendarSearch } from 'lucide-react';

export default function EmptyState({ title = 'Nothing here yet', description = 'When there is something to see, it will appear here.', action }) {
  return <div className="empty-state"><span className="empty-state__icon"><CalendarSearch aria-hidden="true" className="size-6" /></span><h2>{title}</h2><p>{description}</p>{action}</div>;
}
