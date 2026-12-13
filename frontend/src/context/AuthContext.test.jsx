import { render, screen, waitFor } from '@testing-library/react';
import { beforeEach, describe, expect, it, vi } from 'vitest';

vi.mock('../services/authService.js', () => ({
  getCurrentUser: vi.fn(),
  login: vi.fn(),
  register: vi.fn(),
}));

import { getCurrentUser } from '../services/authService.js';
import { AuthProvider, useAuth } from './AuthContext.jsx';

function AuthProbe() {
  const { user } = useAuth();
  return <p>{user ? `authenticated:${user.full_name}` : 'guest'}</p>;
}

describe('AuthContext session validation', () => {
  beforeEach(() => {
    sessionStorage.clear();
  });

  it('clears a stale stored user when profile validation fails after refresh', async () => {
    sessionStorage.setItem('eventhub_access_token', 'expired-token');
    sessionStorage.setItem('eventhub_user', JSON.stringify({ id: 1, full_name: 'Stale User', role: 'USER' }));
    getCurrentUser.mockRejectedValue({ response: { status: 401 } });

    render(<AuthProvider><AuthProbe /></AuthProvider>);

    await waitFor(() => expect(screen.getByText('guest')).toBeInTheDocument());
    expect(sessionStorage.getItem('eventhub_access_token')).toBeNull();
    expect(sessionStorage.getItem('eventhub_user')).toBeNull();
  });
});
