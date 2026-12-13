import { fireEvent, render, screen } from '@testing-library/react';
import { MemoryRouter } from 'react-router-dom';
import { describe, expect, it, vi } from 'vitest';
import AuthForm from './AuthForm.jsx';

function renderAuthForm(props = {}) {
  return render(
    <MemoryRouter>
      <AuthForm mode="register" onSubmit={vi.fn()} {...props} />
    </MemoryRouter>,
  );
}

describe('registration form', () => {
  it('validates required fields and password confirmation', async () => {
    const onSubmit = vi.fn();
    renderAuthForm({ onSubmit });

    fireEvent.change(screen.getByLabelText(/full name/i), { target: { value: 'Riya Shah' } });
    fireEvent.change(screen.getByLabelText(/^email address/i), { target: { value: 'riya@example.com' } });
    fireEvent.change(screen.getByLabelText(/^password/i), { target: { value: 'StrongPass93' } });
    fireEvent.change(screen.getByLabelText(/confirm password/i), { target: { value: 'DifferentPass93' } });
    fireEvent.click(screen.getByRole('button', { name: /create account/i }));

    expect(await screen.findByText(/passwords do not match/i)).toBeInTheDocument();
    expect(onSubmit).not.toHaveBeenCalled();
  });

  it('submits registration fields only and has no role selector', async () => {
    const onSubmit = vi.fn();
    renderAuthForm({ onSubmit });
    fireEvent.change(screen.getByLabelText(/full name/i), { target: { value: 'Riya Shah' } });
    fireEvent.change(screen.getByLabelText(/^email address/i), { target: { value: 'riya@example.com' } });
    fireEvent.change(screen.getByLabelText(/^password/i), { target: { value: 'StrongPass93' } });
    fireEvent.change(screen.getByLabelText(/confirm password/i), { target: { value: 'StrongPass93' } });
    fireEvent.click(screen.getByRole('button', { name: /create account/i }));

    expect(onSubmit).toHaveBeenCalledWith({
      full_name: 'Riya Shah',
      email: 'riya@example.com',
      password: 'StrongPass93',
    });
    expect(screen.queryByLabelText(/role/i)).not.toBeInTheDocument();
  });
});
