import { fireEvent, render, screen } from '@testing-library/react';
import { describe, expect, it, vi } from 'vitest';
import SearchFilters from './SearchFilters.jsx';

describe('SearchFilters', () => {
  it('submits only entered backend query parameters', () => {
    const onApply = vi.fn();
    render(<SearchFilters onApply={onApply} onClear={vi.fn()} resultCount={4} />);

    fireEvent.change(screen.getByLabelText(/event name/i), { target: { value: 'jazz' } });
    fireEvent.change(screen.getByLabelText(/category/i), { target: { value: 'Concert' } });
    fireEvent.change(screen.getByLabelText(/minimum price/i), { target: { value: '100' } });
    fireEvent.click(screen.getByRole('button', { name: /apply filters/i }));

    expect(onApply).toHaveBeenCalledWith({ name: 'jazz', category: 'Concert', min_price: '100' });
    expect(screen.getByText(/4 events/i)).toBeInTheDocument();
  });

  it('clears every filter', () => {
    const onClear = vi.fn();
    render(<SearchFilters onApply={vi.fn()} onClear={onClear} resultCount={0} />);
    fireEvent.change(screen.getByLabelText(/venue/i), { target: { value: 'Hall' } });
    fireEvent.click(screen.getByRole('button', { name: /clear filters/i }));

    expect(onClear).toHaveBeenCalledOnce();
    expect(screen.getByLabelText(/venue/i)).toHaveValue('');
  });

  it('offers all real event seed categories', () => {
    render(<SearchFilters onApply={vi.fn()} onClear={vi.fn()} resultCount={12} />);

    const category = screen.getByLabelText(/category/i);
    for (const value of ['Cricket', 'Technology', 'Cultural', 'Workshop']) {
      expect(category.querySelector(`option[value="${value}"]`)).not.toBeNull();
    }
  });
});
