import { render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import BookingHistoryList from './BookingHistoryList.jsx';

const booking = {
  id: 21,
  event_id: 4,
  event: {
    event_code: 'EVT-2040-04',
    name: 'Film Music Live',
    venue: 'Civic Arts Center',
    category: 'Music',
    starts_at: '2040-08-12T19:00:00Z',
  },
  ticket_quantity: 2,
  total_price: '80.00',
  created_at: '2040-06-01T10:00:00Z',
  status: 'confirmed',
  can_cancel: true,
};

describe('BookingHistoryList', () => {
  it('renders booking data and offers cancellation when eligible', () => {
    render(<BookingHistoryList bookings={[booking]} onCancel={vi.fn()} />);

    expect(screen.getByText('Film Music Live')).toBeInTheDocument();
    expect(screen.getByText(/EVT-2040-04/)).toBeInTheDocument();
    expect(screen.getByText(/2 tickets/i)).toBeInTheDocument();
    expect(screen.getByText(/₹80/)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /cancel booking/i })).toBeEnabled();
  });

  it('disables cancellation for cancelled bookings', () => {
    render(
      <BookingHistoryList
        bookings={[{ ...booking, status: 'cancelled', can_cancel: false }]}
        onCancel={vi.fn()}
      />,
    );
    expect(screen.getByRole('button', { name: /cancelled/i })).toBeDisabled();
  });

  it('shows a useful empty state', () => {
    render(<BookingHistoryList bookings={[]} onCancel={vi.fn()} />);
    expect(screen.getByText(/no bookings yet/i)).toBeInTheDocument();
  });
});
