import { useCallback, useEffect, useMemo, useState } from 'react';
import { Plus, Search } from 'lucide-react';
import AddSeatsModal from '../components/AddSeatsModal.jsx';
import AdminEventForm from '../components/AdminEventForm.jsx';
import ConfirmationDialog from '../components/ConfirmationDialog.jsx';
import EmptyState from '../components/EmptyState.jsx';
import ErrorMessage from '../components/ErrorMessage.jsx';
import EventManagementTable from '../components/EventManagementTable.jsx';
import LoadingSpinner from '../components/LoadingSpinner.jsx';
import { useToast } from '../context/ToastContext.jsx';
import AdminLayout from '../layouts/AdminLayout.jsx';
import { getErrorMessage } from '../services/apiClient.js';
import {
  addEventSeats,
  createEvent,
  deleteEvent,
  getUpcomingEvents,
  searchEvents,
  updateEvent,
} from '../services/eventService.js';

export default function AdminEventsPage() {
  const { notify } = useToast();

  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState('');
  const [query, setQuery] = useState('');
  const [modal, setModal] = useState(null);

  const load = useCallback(async () => {
    setLoading(true);
    setError('');

    try {
      setEvents(await getUpcomingEvents());
    } catch (requestError) {
      setError(
        getErrorMessage(
          requestError,
          'Events could not be loaded.'
        )
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const filtered = useMemo(
    () =>
      events.filter((event) =>
        `${event.event_code} ${event.name} ${event.venue} ${event.category}`
          .toLowerCase()
          .includes(query.trim().toLowerCase())
      ),
    [events, query]
  );

  const saveEvent = async (data) => {
    setSaving(true);

    try {
      if (modal.event) {
        await updateEvent(modal.event.id, data);
      } else {
        await createEvent(data);
      }

      notify(
        modal.event ? 'Event updated.' : 'Event created.',
        'success'
      );

      setModal(null);
      await load();
    } catch (requestError) {
      notify(
        getErrorMessage(
          requestError,
          'Event could not be saved.'
        ),
        'error'
      );
    } finally {
      setSaving(false);
    }
  };

  const removeEvent = async () => {
    setSaving(true);

    try {
      await deleteEvent(modal.event.id);

      notify(
        'Event removed from availability.',
        'success'
      );

      setModal(null);
      await load();
    } catch (requestError) {
      notify(
        getErrorMessage(
          requestError,
          'Event could not be deleted.'
        ),
        'error'
      );
    } finally {
      setSaving(false);
    }
  };

  const addSeats = async (seats) => {
    setSaving(true);

    try {
      await addEventSeats(modal.event.id, seats);

      notify(`${seats} seats added.`, 'success');

      setModal(null);
      await load();
    } catch (requestError) {
      notify(
        getErrorMessage(
          requestError,
          'Seats could not be added.'
        ),
        'error'
      );
    } finally {
      setSaving(false);
    }
  };

  return (
    <AdminLayout>
      <div className="admin-page-heading">
        <div>
          <p className="eyebrow">EVENT OPERATIONS</p>

          <h1>Event management</h1>

          <p>
            Create, update, and manage available seats
            for your upcoming events.
          </p>
        </div>

        <button
          className="button-primary"
          onClick={() => setModal({ type: 'create' })}
        >
          <Plus className="size-4" />
          Add event
        </button>
      </div>

      <section className="admin-panel mt-6">
        <div className="admin-panel__header">
          <div>
            <h2>Upcoming events</h2>

            <p>
              {events.length} active{' '}
              {events.length === 1 ? 'event' : 'events'}
            </p>
          </div>

          <label className="input-icon-wrap admin-table-search">
            <Search className="size-4" />

            <input
              className="input-control pl-10"
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="Search events"
              aria-label="Search events"
            />
          </label>
        </div>

        {loading ? (
          <LoadingSpinner label="Loading events..." />
        ) : error ? (
          <ErrorMessage
            message={error}
            onRetry={load}
          />
        ) : filtered.length ? (
          <EventManagementTable
            events={filtered}
            onEdit={(event) =>
              setModal({ type: 'edit', event })
            }
            onDelete={(event) =>
              setModal({ type: 'delete', event })
            }
            onAddSeats={(event) =>
              setModal({ type: 'seats', event })
            }
          />
        ) : (
          <EmptyState
            title={
              query
                ? 'No matching events'
                : 'No upcoming events'
            }
            description={
              query
                ? 'Try another event name, code, venue, or category.'
                : 'Add an event to make it available to your community.'
            }
            action={
              !query && (
                <button
                  className="button-primary mt-4"
                  onClick={() =>
                    setModal({ type: 'create' })
                  }
                >
                  <Plus className="size-4" />
                  Add event
                </button>
              )
            }
          />
        )}
      </section>

      {modal?.type === 'create' && (
        <AdminEventForm
          loading={saving}
          onClose={() => setModal(null)}
          onSubmit={saveEvent}
        />
      )}

      {modal?.type === 'edit' && (
        <AdminEventForm
          event={modal.event}
          loading={saving}
          onClose={() => setModal(null)}
          onSubmit={saveEvent}
        />
      )}

      {modal?.type === 'seats' && (
        <AddSeatsModal
          event={modal.event}
          loading={saving}
          onClose={() => setModal(null)}
          onSubmit={addSeats}
        />
      )}

      {modal?.type === 'delete' && (
        <ConfirmationDialog
          title="Remove this event?"
          message={`${modal.event.name} will no longer appear in upcoming events. Existing booking history is preserved.`}
          confirmLabel="Remove event"
          loading={saving}
          onCancel={() => setModal(null)}
          onConfirm={removeEvent}
        />
      )}
    </AdminLayout>
  );
}