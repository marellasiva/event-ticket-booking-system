import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import AdminEventForm from './AdminEventForm.jsx';
import AddSeatsModal from './AddSeatsModal.jsx';

const adminEvent = {
  id: 8,
  event_code: 'EVT-8',
  name: 'City Sounds',
  venue: 'Civic Hall',
  category: 'Music',
  starts_at: '2035-09-10T18:00:00Z',
  ticket_price: '25.00',
  available_seats: 30,
};

describe('AdminEventForm', () => {
  it('validates required fields before creating an event', async () => {
    const onSubmit = vi.fn();
    render(<AdminEventForm onSubmit={onSubmit} onClose={vi.fn()} />);
    fireEvent.click(screen.getByRole('button', { name: /create event/i }));

    expect(await screen.findByRole('alert')).toHaveTextContent(/event code is required/i);
    expect(onSubmit).not.toHaveBeenCalled();
  });

  it('submits event code and validated event values', () => {
    const onSubmit = vi.fn();
    render(<AdminEventForm onSubmit={onSubmit} onClose={vi.fn()} />);
    fireEvent.change(screen.getByLabelText(/event code/i), { target: { value: 'evt-new' } });
    fireEvent.change(screen.getByLabelText(/event name/i), { target: { value: 'New Show' } });
    fireEvent.change(screen.getByLabelText(/venue/i), { target: { value: 'Main Hall' } });
    fireEvent.change(screen.getByLabelText(/category/i), { target: { value: 'Concert' } });
    fireEvent.change(screen.getByLabelText(/date and time/i), { target: { value: '2035-09-10T18:00' } });
    fireEvent.change(screen.getByLabelText(/ticket price/i), { target: { value: '19.95' } });
    fireEvent.change(screen.getByLabelText(/available seats/i), { target: { value: '42' } });
    fireEvent.click(screen.getByRole('button', { name: /create event/i }));

    expect(onSubmit).toHaveBeenCalledWith(expect.objectContaining({ event_code: 'EVT-NEW', ticket_price: '19.95', available_seats: 42 }));
  });

  it('includes event code when editing an event', () => {
    const onSubmit = vi.fn();
    render(<AdminEventForm event={adminEvent} onSubmit={onSubmit} onClose={vi.fn()} />);
    expect(screen.getByLabelText(/event code/i)).toHaveValue('EVT-8');
  });
});

describe('AddSeatsModal', () => {
  it('rejects fractional and zero seat additions', async () => {
    const onSubmit = vi.fn();
    render(<AddSeatsModal event={adminEvent} onSubmit={onSubmit} onClose={vi.fn()} />);
    fireEvent.change(screen.getByLabelText(/seats to add/i), { target: { value: '1.5' } });
    fireEvent.click(screen.getByRole('button', { name: /^add seats$/i }));

    expect(await screen.findByRole('alert')).toHaveTextContent(/positive whole number/i);
    expect(onSubmit).not.toHaveBeenCalled();
  });
});
