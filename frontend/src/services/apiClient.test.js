import { beforeEach, describe, expect, it, vi } from 'vitest';
import { clearStoredSession, getErrorMessage, buildBearerHeader } from './apiClient.js';

describe('API client integration helpers', () => {
  beforeEach(() => sessionStorage.clear());

  it('builds a valid bearer authorization header', () => {
    expect(buildBearerHeader('header.payload.signature')).toBe('Bearer header.payload.signature');
  });

  it('clears stored credentials and announces session expiry', () => {
    sessionStorage.setItem('eventhub_access_token', 'expired-token');
    sessionStorage.setItem('eventhub_user', '{"id":1}');
    const listener = vi.fn();
    window.addEventListener('eventhub:session-expired', listener, { once: true });

    clearStoredSession();

    expect(sessionStorage.getItem('eventhub_access_token')).toBeNull();
    expect(sessionStorage.getItem('eventhub_user')).toBeNull();
    expect(listener).toHaveBeenCalledOnce();
  });

  it('preserves FastAPI detail strings and network messages', () => {
    expect(getErrorMessage({ response: { data: { detail: 'Insufficient seats available' } } })).toBe('Insufficient seats available');
    expect(getErrorMessage({ message: 'Network Error' })).toMatch(/could not reach/i);
  });
});
