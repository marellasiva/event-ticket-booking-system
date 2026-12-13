import { createContext, useContext, useEffect, useMemo, useState } from 'react';
import { getCurrentUser, login as loginRequest, register as registerRequest } from '../services/authService.js';

const AuthContext = createContext(null);
const TOKEN_KEY = 'eventhub_access_token';
const USER_KEY = 'eventhub_user';

function readStoredUser() {
  try { return JSON.parse(sessionStorage.getItem(USER_KEY) || 'null'); }
  catch { return null; }
}

export function AuthProvider({ children, initialUser }) {
  const [user, setUser] = useState(() => initialUser !== undefined ? initialUser : readStoredUser());
  const [loading, setLoading] = useState(false);

  useEffect(() => {
    const handleExpired = () => setUser(null);
    window.addEventListener('eventhub:session-expired', handleExpired);
    return () => window.removeEventListener('eventhub:session-expired', handleExpired);
  }, []);

  useEffect(() => {
    if (initialUser !== undefined) return;
    const token = sessionStorage.getItem(TOKEN_KEY);
    if (!token) {
      setUser(null);
      return;
    }

    let active = true;
    getCurrentUser()
      .then((profile) => {
        if (!active) return;
        sessionStorage.setItem(USER_KEY, JSON.stringify(profile));
        setUser(profile);
      })
      .catch(() => {
        if (!active) return;
        sessionStorage.removeItem(TOKEN_KEY);
        sessionStorage.removeItem(USER_KEY);
        setUser(null);
      });

    return () => { active = false; };
  }, [initialUser]);

  const login = async (credentials) => {
    setLoading(true);
    sessionStorage.removeItem(TOKEN_KEY);
    sessionStorage.removeItem(USER_KEY);
    setUser(null);
    try {
      const tokenData = await loginRequest(credentials);
      sessionStorage.setItem(TOKEN_KEY, tokenData.access_token);
      try {
        const profile = await getCurrentUser();
        sessionStorage.setItem(USER_KEY, JSON.stringify(profile));
        setUser(profile);
        return profile;
      } catch (error) {
        sessionStorage.removeItem(TOKEN_KEY);
        throw error;
      }
    } finally { setLoading(false); }
  };

  const register = async (details) => {
    setLoading(true);
    try { return await registerRequest(details); }
    finally { setLoading(false); }
  };

  const logout = () => {
    sessionStorage.removeItem(TOKEN_KEY);
    sessionStorage.removeItem(USER_KEY);
    setUser(null);
  };

  const value = useMemo(() => ({ user, loading, login, register, logout, token: sessionStorage.getItem(TOKEN_KEY) }), [user, loading]);
  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error('useAuth must be used within AuthProvider');
  return context;
}
