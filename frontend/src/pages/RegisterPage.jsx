import { Navigate, useNavigate } from 'react-router-dom';
import AuthForm from '../components/AuthForm.jsx';
import { useAuth } from '../context/AuthContext.jsx';
import { useToast } from '../context/ToastContext.jsx';
import { getErrorMessage } from '../services/apiClient.js';

export default function RegisterPage() {
  const { user, register, loading } = useAuth();
  const { notify } = useToast();
  const navigate = useNavigate();
  if (user) return <Navigate to={user.role === 'ADMIN' ? '/admin' : '/dashboard'} replace />;

  const submit = async (details) => {
    try {
      await register(details);
      notify('Account created. Sign in to explore events.', 'success');
      navigate('/login', { replace: true });
    } catch (error) {
      notify(getErrorMessage(error, 'We could not create your account.'), 'error');
    }
  };
  return <main className="auth-page"><div className="auth-page__story"><div className="auth-story-content"><p className="auth-story-kicker">DISCOVER. BOOK. EXPERIENCE.</p><h2>Find your people.<br /><span>Find your moment.</span></h2><p>One account for the concerts, culture, and local experiences that make a city feel alive.</p><div className="auth-story-note"><span className="size-2 rounded-full bg-emerald-400" />Secure by design. Always your choice.</div></div><div className="auth-page__art" aria-hidden="true"><div className="stage-light stage-light--one" /><div className="stage-light stage-light--two" /><div className="stage-line" /></div></div><div className="auth-page__form"><AuthForm mode="register" onSubmit={submit} loading={loading} /></div></main>;
}
