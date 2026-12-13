import { ArrowLeft, Compass } from 'lucide-react';
import { Link } from 'react-router-dom';

export default function NotFoundPage() {
  return <main className="not-found"><span className="not-found__icon"><Compass className="size-7" /></span><p className="eyebrow mt-6">404 · WRONG TURN</p><h1>This event isn’t on the map.</h1><p>The page may have moved, or the address might be out of date.</p><Link className="button-primary mt-6" to="/dashboard"><ArrowLeft className="size-4" />Back to EventHub</Link></main>;
}
