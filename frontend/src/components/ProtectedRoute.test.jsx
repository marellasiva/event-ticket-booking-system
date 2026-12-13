import { render, screen } from '@testing-library/react';
import { MemoryRouter, Route, Routes } from 'react-router-dom';
import { describe, expect, it } from 'vitest';
import { AuthProvider } from '../context/AuthContext.jsx';
import ProtectedRoute from './ProtectedRoute.jsx';

function renderProtected(role) {
  const user = role ? { id: 1, full_name: 'Test User', role } : null;
  return render(
    <MemoryRouter initialEntries={['/private']}>
      <AuthProvider initialUser={user}>
        <Routes>
          <Route path="/login" element={<p>Login page</p>} />
          <Route path="/dashboard" element={<p>Dashboard page</p>} />
          <Route element={<ProtectedRoute />}>
            <Route path="/private" element={<p>Private page</p>} />
          </Route>
          <Route element={<ProtectedRoute adminOnly />}>
            <Route path="/admin-only" element={<p>Admin page</p>} />
          </Route>
        </Routes>
      </AuthProvider>
    </MemoryRouter>,
  );
}

describe('ProtectedRoute', () => {
  it('redirects guests to login', () => {
    renderProtected(null);
    expect(screen.getByText('Login page')).toBeInTheDocument();
  });

  it('allows an authenticated user to reach a protected page', () => {
    renderProtected('USER');
    expect(screen.getByText('Private page')).toBeInTheDocument();
  });

  it('redirects a normal user away from admin routes', () => {
    window.history.replaceState({}, '', '/admin-only');
    renderProtected('USER');
    expect(screen.getByText('Dashboard page')).toBeInTheDocument();
  });

  it('allows an administrator to reach admin routes', () => {
    window.history.replaceState({}, '', '/admin-only');
    renderProtected('ADMIN');
    expect(screen.getByText('Admin page')).toBeInTheDocument();
  });
});
