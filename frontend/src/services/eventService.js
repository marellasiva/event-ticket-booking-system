import { apiClient } from './apiClient.js';

export async function getUpcomingEvents() {
  const { data } = await apiClient.get('/events');
  return data;
}

export async function searchEvents(filters = {}) {
  const params = Object.fromEntries(Object.entries(filters).filter(([, value]) => value !== '' && value != null));
  const { data } = await apiClient.get('/events/search', { params });
  return data;
}

export async function createEvent(event) {
  const { data } = await apiClient.post('/events', event);
  return data;
}

export async function updateEvent(id, changes) {
  const { data } = await apiClient.put(`/events/${id}`, changes);
  return data;
}

export async function deleteEvent(id) {
  await apiClient.delete(`/events/${id}`);
}

export async function addEventSeats(id, seats) {
  const { data } = await apiClient.post(`/events/${id}/add-seats`, { seats });
  return data;
}

export async function bookEvent(id, tickets) {
  const { data } = await apiClient.post(`/events/${id}/book`, { tickets });
  return data;
}
