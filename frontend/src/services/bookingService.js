import { apiClient } from './apiClient.js';

export async function getMyBookings() {
  const { data } = await apiClient.get('/bookings/me');
  return data;
}

export async function cancelBooking(id) {
  const { data } = await apiClient.post(`/bookings/${id}/cancel`);
  return data;
}
