import axios from 'axios';

const baseURL = import.meta.env.VITE_API_BASE_URL || '/api';

export const apiClient = axios.create({
  baseURL,
  timeout: 12000,
  headers: { Accept: 'application/json' },
});

export function buildBearerHeader(token) {
  return token ? `Bearer ${token}` : undefined;
}

export function clearStoredSession() {
  sessionStorage.removeItem('eventhub_access_token');
  sessionStorage.removeItem('eventhub_user');
  window.dispatchEvent(new CustomEvent('eventhub:session-expired'));
}

apiClient.interceptors.request.use((config) => {
  const token = sessionStorage.getItem('eventhub_access_token');
  const authorization = buildBearerHeader(token);
  if (authorization) config.headers.Authorization = authorization;
  else delete config.headers.Authorization;
  return config;
});

apiClient.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error?.response?.status === 401) clearStoredSession();
    return Promise.reject(error);
  },
);

export function getErrorMessage(error, fallback = 'Something went wrong. Please try again.') {
  const detail = error?.response?.data?.detail;
  if (typeof detail === 'string') return detail;
  if (Array.isArray(detail)) return detail.map((item) => item.msg).join('. ');
  return error?.message === 'Network Error' || error?.code === 'ERR_NETWORK'
    ? 'Could not reach EventHub. Check that the backend is running and try again.'
    : fallback;
}
