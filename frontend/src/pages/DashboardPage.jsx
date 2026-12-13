import { useCallback, useEffect, useMemo, useState } from 'react';
import { ArrowRight, CalendarHeart, Compass, Sparkles } from 'lucide-react';
import AppLayout from '../layouts/AppLayout.jsx';
import BookingModal from '../components/BookingModal.jsx';
import EmptyState from '../components/EmptyState.jsx';
import ErrorMessage from '../components/ErrorMessage.jsx';
import EventCard from '../components/EventCard.jsx';
import LoadingSpinner from '../components/LoadingSpinner.jsx';
import SearchFilters from '../components/SearchFilters.jsx';
import { useAuth } from '../context/AuthContext.jsx';
import { useToast } from '../context/ToastContext.jsx';
import { getErrorMessage } from '../services/apiClient.js';
import {
  bookEvent,
  getUpcomingEvents,
  searchEvents,
} from '../services/eventService.js';

export default function DashboardPage() {
  const { user } = useAuth();
  const { notify } = useToast();

  const [events, setEvents] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');
  const [filters, setFilters] = useState({});
  const [selectedEvent, setSelectedEvent] = useState(null);
  const [booking, setBooking] = useState(false);

  const loadEvents = useCallback(async (nextFilters = {}) => {
    setLoading(true);
    setError('');

    try {
      const results = Object.keys(nextFilters).length
        ? await searchEvents(nextFilters)
        : await getUpcomingEvents();

      setEvents(results);
    } catch (requestError) {
      setError(
        getErrorMessage(requestError, 'Events could not be loaded.')
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadEvents();
  }, [loadEvents]);

  useEffect(() => {
    const refresh = () => loadEvents(filters);

    window.addEventListener(
      'eventhub:inventory-changed',
      refresh
    );

    return () =>
      window.removeEventListener(
        'eventhub:inventory-changed',
        refresh
      );
  }, [loadEvents, filters]);

  const greetingName = useMemo(
    () => (user?.full_name || user?.email || 'there').split(' ')[0],
    [user]
  );

  const confirmBooking = async (tickets) => {
    if (!selectedEvent) return;

    setBooking(true);

    try {
      const confirmation = await bookEvent(
        selectedEvent.id,
        tickets
      );

      notify(
        `Booking confirmed - ${tickets} ${
          tickets === 1 ? 'ticket' : 'tickets'
        } reserved.`,
        'success'
      );

      setSelectedEvent(null);

      window.dispatchEvent(
        new CustomEvent('eventhub:inventory-changed')
      );

      await loadEvents(filters);

      return confirmation;
    } catch (requestError) {
      notify(
        getErrorMessage(
          requestError,
          'Booking could not be completed.'
        ),
        'error'
      );
    } finally {
      setBooking(false);
    }
  };

  return (
    <AppLayout>
      <div className="page-wrap">
        <section className="welcome-banner">
          <div className="welcome-banner__copy">
            <p className="eyebrow eyebrow--light">
              <Sparkles className="size-3.5" />
              THE CITY IS YOURS
            </p>

            <h1>Good to see you, {greetingName}.</h1>

            <p>
              Find the experiences that turn an ordinary day
              into a story worth telling.
            </p>

            <div className="welcome-banner__actions">
              <a className="button-light" href="#discover">
                Explore events
                <ArrowRight className="size-4" />
              </a>

              <span>
                <CalendarHeart className="size-4" />
                Thoughtfully curated moments
              </span>
            </div>
          </div>

          <div
            className="welcome-banner__art"
            aria-hidden="true"
          >
            <div className="welcome-banner__sun" />

            <div className="welcome-banner__arch">
              <span>MAKE IT A NIGHT</span>
            </div>
          </div>
        </section>

        <section
          id="discover"
          className="mt-9 scroll-mt-24"
        >
          <div className="section-heading">
            <div>
              <p className="eyebrow">
                <Compass className="size-3.5" />
                GO OUT AND FEEL SOMETHING
              </p>

              <h2>Find your next moment</h2>

              <p>Browse upcoming events across your city.</p>
            </div>
          </div>

          <div className="mt-5">
            <SearchFilters
              onApply={(next) => {
                setFilters(next);
                loadEvents(next);
              }}
              onClear={() => {
                setFilters({});
                loadEvents();
              }}
              resultCount={events.length}
            />
          </div>

          {loading ? (
            <LoadingSpinner label="Finding events..." />
          ) : error ? (
            <ErrorMessage
              message={error}
              onRetry={() => loadEvents(filters)}
            />
          ) : events.length ? (
            <div className="mt-6 grid gap-5 sm:grid-cols-2 xl:grid-cols-3">
              {events.map((event) => (
                <EventCard
                  key={event.id}
                  event={event}
                  onBook={setSelectedEvent}
                />
              ))}
            </div>
          ) : (
            <EmptyState
              title={
                Object.keys(filters).length
                  ? 'No matching events'
                  : 'The calendar is quiet for now'
              }
              description={
                Object.keys(filters).length
                  ? 'Try adjusting your filters to discover more.'
                  : 'Check back soon for upcoming experiences.'
              }
            />
          )}
        </section>
      </div>

      {selectedEvent && (
        <BookingModal
          event={selectedEvent}
          loading={booking}
          onClose={() => setSelectedEvent(null)}
          onConfirm={confirmBooking}
        />
      )}
    </AppLayout>
  );
}