import { AlertCircle, RefreshCw } from 'lucide-react';

export default function ErrorMessage({ message, onRetry }) {
  return <div className="error-panel" role="alert"><span className="error-panel__icon"><AlertCircle className="size-5" /></span><div className="min-w-0"><h2>We hit a snag</h2><p>{message}</p></div>{onRetry && <button className="button-secondary ml-auto shrink-0" onClick={onRetry}><RefreshCw className="size-4" />Try again</button>}</div>;
}
