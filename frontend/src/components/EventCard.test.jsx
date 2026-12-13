import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import EventCard from './EventCard.jsx';

const event = {
  id: 17,
  event_code: 'EVT-2035-17',
  name: 'Midnight Jazz Sessions',
  venue: 'The Glasshouse',
  category: 'Music',
  starts_at: '2035-06-15T20:00:00Z',
  ticket_price: '1250.00',
  available_seats: 24,
};

describe('EventCard', () => {
  it('shows event details, price in INR, seats, and booking action', () => {
    render(<EventCard event={event} onBook={vi.fn()} />);

    expect(screen.getByText('Midnight Jazz Sessions')).toBeInTheDocument();
    expect(screen.getByText('EVT-2035-17')).toBeInTheDocument();
    expect(screen.getByText('The Glasshouse')).toBeInTheDocument();
    expect(screen.getByText(/₹1,250/)).toBeInTheDocument();
    expect(screen.getByText(/24 seats left/i)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /book now/i })).toBeEnabled();
  });

  it.each([
    [{ ...event, available_seats: 0 }, /sold out/i],
    [{ ...event, starts_at: '2020-06-15T20:00:00Z' }, /event started/i],
  ])('disables booking for unavailable events', (unavailableEvent, status) => {
    render(<EventCard event={unavailableEvent} onBook={vi.fn()} />);

    expect(screen.getByText(status)).toBeInTheDocument();
    expect(screen.getByRole('button', { name: /book now/i })).toBeDisabled();
  });

  it('sends the selected event when Book now is clicked', () => {
    const onBook = vi.fn();
    render(<EventCard event={event} onBook={onBook} />);

    fireEvent.click(screen.getByRole('button', { name: /book now/i }));

    expect(onBook).toHaveBeenCalledWith(event);
  });
});
