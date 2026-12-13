import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import BookingModal from './BookingModal.jsx';

const event = {
  id: 8,
  event_code: 'EVT-8',
  name: 'Evening at the Museum',
  venue: 'City Museum',
  category: 'Arts',
  starts_at: '2035-08-20T18:00:00Z',
  ticket_price: '19.95',
  available_seats: 5,
};

describe('BookingModal', () => {
  it('updates ticket quantity and calculates a precise total', () => {
    render(<BookingModal event={event} onClose={vi.fn()} onConfirm={vi.fn()} />);

    expect(screen.getByText('₹19.95')).toBeInTheDocument();
    fireEvent.click(screen.getByRole('button', { name: /increase tickets/i }));
    expect(screen.getByLabelText(/ticket quantity/i)).toHaveValue(2);
    expect(screen.getByText('₹39.90')).toBeInTheDocument();
  });

  it('rejects quantities exceeding remaining seats', () => {
    render(<BookingModal event={event} onClose={vi.fn()} onConfirm={vi.fn()} />);
    fireEvent.change(screen.getByLabelText(/ticket quantity/i), { target: { value: '6' } });

    expect(screen.getByRole('alert')).toHaveTextContent(/only 5 seats/i);
    expect(screen.getByRole('button', { name: /confirm booking/i })).toBeDisabled();
  });

  it('disables confirmation for sold-out events', () => {
    render(
      <BookingModal
        event={{ ...event, available_seats: 0 }}
        onClose={vi.fn()}
        onConfirm={vi.fn()}
      />,
    );

    expect(screen.getByRole('button', { name: /confirm booking/i })).toBeDisabled();
    expect(screen.getByRole('alert')).toHaveTextContent(/sold out/i);
  });

  it('confirms the validated quantity', () => {
    const onConfirm = vi.fn();
    render(<BookingModal event={event} onClose={vi.fn()} onConfirm={onConfirm} />);
    fireEvent.click(screen.getByRole('button', { name: /increase tickets/i }));
    fireEvent.click(screen.getByRole('button', { name: /confirm booking/i }));

    expect(onConfirm).toHaveBeenCalledWith(2);
  });
});
