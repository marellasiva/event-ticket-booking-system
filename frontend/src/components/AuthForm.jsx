import { Eye, EyeOff, TicketCheck } from 'lucide-react';
import { useState } from 'react';
import { Link } from 'react-router-dom';

export default function AuthForm({ mode = 'login', onSubmit, loading = false, error = '' }) {
  const registering = mode === 'register';
  const [values, setValues] = useState({ full_name: '', email: '', password: '', confirm_password: '' });
  const [visible, setVisible] = useState(false);
  const [formError, setFormError] = useState('');
  const update = (key) => (event) => setValues((current) => ({ ...current, [key]: event.target.value }));

  const submit = (event) => {
    event.preventDefault();
    setFormError('');
    if (!values.email.trim()) return setFormError('Enter your email address.');
    if (!/^\S+@\S+\.\S+$/.test(values.email)) return setFormError('Enter a valid email address.');
    if (!values.password || values.password.length < 8) return setFormError('Password must be at least 8 characters.');
    if (registering && !values.full_name.trim()) return setFormError('Enter your full name.');
    if (registering && values.password !== values.confirm_password) return setFormError('Passwords do not match.');
    const payload = registering
      ? { full_name: values.full_name.trim(), email: values.email.trim(), password: values.password }
      : { email: values.email.trim(), password: values.password };
    onSubmit?.(payload);
  };

  return (
    <div className="auth-card">
      <Link to="/" className="brand-lockup" aria-label="EventHub home"><span className="brand-mark"><TicketCheck className="size-5" /></span><span>EventHub</span></Link>
      <div className="mt-8">
        <p className="eyebrow">DISCOVER. BOOK. EXPERIENCE.</p>
        <h1 className="mt-2 text-3xl font-bold tracking-tight text-slate-950">{registering ? 'Create your account' : 'Welcome back'}</h1>
        <p className="mt-2 text-sm leading-6 text-slate-600">{registering ? 'Join EventHub and start planning memorable nights out.' : 'Sign in to pick up where your next great experience begins.'}</p>
      </div>
      <form className="mt-7 space-y-4" onSubmit={submit} noValidate>
        {registering && <label className="field-label">Full name<input className="input-control" autoComplete="name" value={values.full_name} onChange={update('full_name')} placeholder="Your full name" /></label>}
        <label className="field-label">Email address<input className="input-control" type="email" autoComplete="email" value={values.email} onChange={update('email')} placeholder="you@example.com" /></label>
        <label className="field-label">Password
          <span className="password-field"><input className="input-control pr-12" type={visible ? 'text' : 'password'} autoComplete={registering ? 'new-password' : 'current-password'} value={values.password} onChange={update('password')} placeholder="At least 8 characters" /><button className="password-toggle" type="button" aria-label={visible ? 'Hide password' : 'Show password'} onClick={() => setVisible((current) => !current)}>{visible ? <EyeOff className="size-4" /> : <Eye className="size-4" />}</button></span>
        </label>
        {registering && <>
          <label className="field-label">Confirm password<input className="input-control" type={visible ? 'text' : 'password'} autoComplete="new-password" value={values.confirm_password} onChange={update('confirm_password')} placeholder="Enter your password again" /></label>
          <p className="text-xs leading-5 text-slate-500">Use 8 or more characters. Your password is protected with secure hashing.</p>
        </>}
        {(formError || error) && <p className="form-error" role="alert">{formError || error}</p>}
        <button className="button-primary w-full justify-center py-3" type="submit" disabled={loading}>{loading ? 'Please wait…' : registering ? 'Create account' : 'Sign in'}</button>
      </form>
      <p className="mt-6 text-center text-sm text-slate-600">{registering ? 'Already have an account?' : 'New to EventHub?'}{' '}
        <Link className="font-semibold text-indigo-700 hover:text-indigo-800" to={registering ? '/login' : '/register'}>{registering ? 'Sign in' : 'Create an account'}</Link>
      </p>
    </div>
  );
}
