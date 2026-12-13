import { apiClient } from './apiClient.js';

export async function register(details) {
  const { data } = await apiClient.post('/auth/register', details);
  return data;
}

export async function login(credentials) {
  const { data } = await apiClient.post('/auth/login', credentials);
  return data;
}

export async function getCurrentUser() {
  const { data } = await apiClient.get('/auth/me');
  return data;
}
