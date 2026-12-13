import { Navigate, useLocation, useNavigate } from 'react-router-dom';
import AuthForm from '../components/AuthForm.jsx';
import LoadingSpinner from '../components/LoadingSpinner.jsx';
import { useAuth } from '../context/AuthContext.jsx';
import { useToast } from '../context/ToastContext.jsx';
import { getErrorMessage } from '../services/apiClient.js';

export default function LoginPage() {
  const { user, login, loading } = useAuth();
  const { notify } = useToast();
  const navigate = useNavigate();
  const location = useLocation();
  if (user) return <Navigate to={user.role === 'ADMIN' ? '/admin' : '/dashboard'} replace />;

  const submit = async (credentials) => {
    try {
      const profile = await login(credentials);
      notify('Welcome back to EventHub.', 'success');
      navigate(location.state?.from?.pathname || (profile.role === 'ADMIN' ? '/admin' : '/dashboard'), { replace: true });
    } catch (error) {
      notify(getErrorMessage(error, 'Email or password is incorrect.'), 'error');
    }
  };
  return <main className="auth-page"><div className="auth-page__story"><div className="auth-story-content"><p className="auth-story-kicker">YOUR NEXT GREAT NIGHT OUT</p><h2>Make room for<br /><span>what moves you.</span></h2><p>Discover the live moments, new voices, and shared experiences worth showing up for.</p><div className="auth-story-note"><span className="size-2 rounded-full bg-emerald-400" />Thoughtfully curated. Easy to book.</div></div><div className="auth-page__art" aria-hidden="true"><div className="stage-light stage-light--one" /><div className="stage-light stage-light--two" /><div className="stage-line" /></div></div><div className="auth-page__form">{loading ? <LoadingSpinner label="Signing you in…" /> : <AuthForm mode="login" onSubmit={submit} />}</div></main>;
}
