import { useCallback, useEffect, useState } from 'react';
import { TicketCheck } from 'lucide-react';
import BookingHistoryList from '../components/BookingHistoryList.jsx';
import ConfirmationDialog from '../components/ConfirmationDialog.jsx';
import ErrorMessage from '../components/ErrorMessage.jsx';
import LoadingSpinner from '../components/LoadingSpinner.jsx';
import { useToast } from '../context/ToastContext.jsx';
import AppLayout from '../layouts/AppLayout.jsx';
import { getErrorMessage } from '../services/apiClient.js';
import {
  cancelBooking,
  getMyBookings,
} from '../services/bookingService.js';

export default function BookingsPage() {
  const { notify } = useToast();

  const [bookings, setBookings] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [selected, setSelected] = useState(null);
  const [cancelling, setCancelling] = useState(false);

  const load = useCallback(async () => {
    setLoading(true);
    setError('');

    try {
      setBookings(await getMyBookings());
    } catch (requestError) {
      setError(
        getErrorMessage(
          requestError,
          'Booking history could not be loaded.'
        )
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const confirmCancellation = async () => {
    if (!selected) return;

    setCancelling(true);

    try {
      const result = await cancelBooking(selected.id);

      notify(
        `${result.message} - ${result.seats_restored} seats returned to the event.`,
        'success'
      );

      setSelected(null);

      window.dispatchEvent(
        new CustomEvent('eventhub:inventory-changed')
      );

      await load();
    } catch (requestError) {
      notify(
        getErrorMessage(
          requestError,
          'Cancellation could not be completed.'
        ),
        'error'
      );
    } finally {
      setCancelling(false);
    }
  };

  return (
    <AppLayout>
      <div className="page-wrap page-wrap--narrow">
        <div className="page-heading">
          <div className="page-heading__icon">
            <TicketCheck className="size-5" />
          </div>

          <div>
            <p className="eyebrow">YOUR EVENT PASSPORT</p>
            <h1>My bookings</h1>
            <p>All your plans, together in one place.</p>
          </div>
        </div>

        <div className="mt-7">
          {loading ? (
            <LoadingSpinner label="Loading your bookings..." />
          ) : error ? (
            <ErrorMessage
              message={error}
              onRetry={load}
            />
          ) : (
            <BookingHistoryList
              bookings={bookings}
              onCancel={setSelected}
            />
          )}
        </div>
      </div>

      {selected && (
        <ConfirmationDialog
          title="Cancel this booking?"
          message={`You are cancelling ${selected.ticket_quantity} ${
            selected.ticket_quantity === 1 ? 'ticket' : 'tickets'
          } for ${selected.event.name}. The seats will be returned to availability. Your original booking record and total will remain in your history.`}
          confirmLabel="Yes, cancel booking"
          loading={cancelling}
          onCancel={() => setSelected(null)}
          onConfirm={confirmCancellation}
        />
      )}
    </AppLayout>
  );
}