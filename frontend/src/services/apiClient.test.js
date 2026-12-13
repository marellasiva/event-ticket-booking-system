import { describe, expect, it, vi } from 'vitest';

import { clearStoredSession, getErrorMessage } from './apiClient.js';

describe('api client error handling', () => {
  it('turns backend validation details into readable messages', () => {
    const error = {
      response: {
        data: {
          detail: [
            { msg: 'Email is required' },
            { msg: 'Password is too short' },
          ],
        },
      },
    };

    expect(getErrorMessage(error)).toBe('Email is required. Password is too short');
  });

  it('clears a stale session and notifies AuthContext when unauthorized', () => {
    sessionStorage.setItem('eventhub_access_token', 'stale-token');
    sessionStorage.setItem('eventhub_user', '{"id":1}');
    const listener = vi.fn();
    window.addEventListener('eventhub:session-expired', listener, { once: true });

    clearStoredSession();

    expect(sessionStorage.getItem('eventhub_access_token')).toBeNull();
    expect(sessionStorage.getItem('eventhub_user')).toBeNull();
    expect(listener).toHaveBeenCalledOnce();
  });
});
