# EventHub â€“ Event Ticket Booking System

EventHub is a full-stack event discovery and ticket booking application being built for the Incubyte Software Craftsperson Apprenticeship assessment. It will provide a FastAPI API and a React single-page application backed by persistent SQLite storage.

> **Development status:** Phase 9 complete (authentication, event management/search, ticket booking, booking history, and cancellation). The Phase 8 React/Tailwind interface is implemented; complete API mutation integration is being finalized in Phase 9.

## Planned features

- User registration and JWT login with USER/ADMIN authorization.
- Admin-managed events, inventory, and event search/filtering.
- Transaction-safe ticket reservations, booking history, and cancellation.
- Responsive React interface connected to the API.
- Persistent SQLite configuration and relational User, Event, and Booking models.
- Argon2id password hashing, bearer JWT authentication, and USER/ADMIN authorization dependencies.
- Admin event CRUD, authenticated upcoming-event listing, and transactional seat inventory adjustments.
- Authenticated database-backed event search with optional composable filters.
- Authenticated ticket booking with price snapshots, transactional seat deduction, and oversell protection.
- Owner-scoped booking history and one-time transactional cancellation with seat restoration.
- Isolated backend test database and genuine Red-Green-Refactor development.

## Technology stack

- **Backend:** Python 3.12, FastAPI, SQLAlchemy 2, SQLite, PyJWT, pwdlib/Argon2.
- **Frontend:** React, Vite, Tailwind CSS, Axios, React Router.
- **Tests:** pytest, HTTPX, pytest-cov.
- **Tooling:** Git; npm on Windows via `npm.cmd`.

## Project structure

```text
backend/
  app/                 API package and feature modules
    core/ models/ routers/ schemas/ services/
  tests/               unit/ and integration/ test suites
  requirements.txt
  .env.example
frontend/
  src/                 components/, pages/, services/, context/
prompts/               Place complete, unmodified AI conversation exports here
screenshots/           Add genuine application screenshots here
README.md
.gitignore
```

## Setup

### Prerequisites

Python 3.12, Node.js, npm, and Git. On Windows PowerShell, use `npm.cmd` (and `npx.cmd` when needed); do not change the execution policy. If Node is missing from a new terminal, append `C:\Program Files\nodejs` to that terminal's PATH.

### Backend

1. From the repository root, create a virtual environment: `py.exe -3.12 -m venv backend/.venv`.
2. Install dependencies: `backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt`.
3. Copy `backend/.env.example` to `backend/.env` and replace `JWT_SECRET_KEY` with a randomly generated secret of at least 32 characters. Never commit `.env`.
4. Start the API from `backend/` with `.venv\Scripts\python.exe -m uvicorn app.main:app --reload`.
5. Open `http://127.0.0.1:8000/docs` for the interactive Swagger UI.

SQLite uses a persistent file database (`eventhub.db` by default); in-memory SQLite is rejected for the application database, and local database files are ignored by Git. SQLAlchemy sessions are request-scoped and always closed. Foreign-key checks are enabled for every SQLite connection. `initialize_database()` creates missing tables and can safely be run more than once.

The relational model has three entities: each User can have many Bookings; each Event can have many Bookings; each Booking refers to exactly one User and one Event. Email and event code are unique, and foreign keys/check constraints protect references, positive whole ticket quantities, nonnegative totals/seats, and monetary values. Prices use `Decimal`/`NUMERIC`, and event/booking timestamps are stored and returned as timezone-aware UTC instants.

Create `backend/.env` from the example before importing the application settings. Set `JWT_SECRET_KEY` to a randomly generated secret with at least 32 characters; production rejects the example placeholder. `JWT_ALGORITHM` and `ACCESS_TOKEN_EXPIRE_MINUTES` are configurable in the environment. Do not commit the resulting `.env` file.

### Frontend

From `frontend/`, install packages with `npm.cmd install` and start the development server with `npm.cmd run dev`. The Vite client will be configured to use the local API as backend integration is implemented.

### Admin account

Public registration always assigns the `USER` role and rejects extra fields such as `role`. To bootstrap the first administrator, start from `backend/` and run `.venv\Scripts\python.exe -m app.admin_cli`. The command prompts for a name, email, password, and confirmation; password input is hidden. It validates the same registration fields, stores an Argon2id hash, and refuses to run if an administrator already exists. The bootstrap process uses the configured local database; do not use sample/default credentials or place an administrator password in source control.

## API

The planned API contract includes:

| Method | Path | Access |
| --- | --- | --- |
| POST | `/api/auth/register` | Public; creates USER |
| POST | `/api/auth/login` | Public; returns bearer token |
| POST | `/api/events` | Implemented; Admin |
| GET | `/api/events` | Implemented; Authenticated |
| GET | `/api/events/search` | Implemented; Authenticated |
| PUT | `/api/events/{id}` | Implemented; Admin |
| DELETE | `/api/events/{id}` | Implemented; Admin |
| POST | `/api/events/{id}/book` | Implemented; Authenticated |
| POST | `/api/events/{id}/add-seats` | Implemented; Admin |
| GET | `/api/bookings/me` | Implemented; Authenticated, own bookings only |
| POST | `/api/bookings/{id}/cancel` | Implemented; Authenticated, owner only |

All 11 required backend API endpoints are implemented. In Swagger, register and log in, then click **Authorize** and enter `Bearer <access_token>`. Normal users and admins can call the authenticated event/search and booking endpoints; event creation, updates, deletion, and seat changes require an admin token. Booking history is limited to the JWT user's own account, and cancellation additionally verifies booking ownership. Admin-only operations use a shared dependency that validates the JWT and checks the user's persisted role. Event codes are normalized and checked before writes, with the database unique constraint as the final protection against concurrent duplicates. Event deletion is **soft deletion**: it marks the event unavailable, hides it from upcoming results, and retains the event row so existing booking foreign keys and purchase history remain intact. Seat additions use one atomic SQL update, so concurrent increments do not overwrite each other; request validation happens before the transaction and invalid quantities leave inventory unchanged.

### Event search

`GET /api/events/search` accepts any combination of these optional query parameters:

| Parameter | Meaning |
| --- | --- |
| `name` | Case-insensitive partial event-name match |
| `venue` | Case-insensitive partial venue match |
| `category` | Case-insensitive exact category match |
| `start_date` | Inclusive start calendar date in `YYYY-MM-DD` (UTC) |
| `end_date` | Inclusive end calendar date in `YYYY-MM-DD` (UTC) |
| `min_price` | Inclusive minimum price; nonnegative, at most 2 decimal places |
| `max_price` | Inclusive maximum price; nonnegative, at most 2 decimal places |

Filters combine with AND. Blank parameter values are ignored; with no effective filters, the endpoint returns all upcoming, non-deleted events. Sold-out events remain searchable. Results include full event details and are sorted by start time. A non-date, reversed date range, negative price, or minimum above maximum returns HTTP 422; a valid search with no matches returns an empty list.

Example request:

```text
GET /api/events/search?category=Concert&min_price=100&max_price=1000
```

Search uses parameterized SQLAlchemy predicates, not in-memory or hardcoded event data. Text input is treated as literal search text (including SQL `LIKE` wildcard characters), while date bounds are converted to UTC day boundaries.

### Ticket booking

`POST /api/events/{event_id}/book` requires a bearer token and a JSON body containing a positive whole-number `tickets` value. Booleans, fractions, zero, negative values, strings, and missing quantities are rejected. The API returns a booking ID, authenticated user ID, event ID and summary, ticket quantity, confirmation timestamp/status, and the total charged.

```text
POST /api/events/42/book
Authorization: Bearer <access_token>
Content-Type: application/json

{"tickets": 2}
```

The server calculates `total_price` from the event's `Decimal` ticket price at booking time and stores that total on the booking. It conditionally decrements seats with one SQL `UPDATE` that succeeds only if enough seats remain and the event is still active and upcoming. The booking insert and seat update commit together in one SQLite transaction; if insertion or commit fails, both changes roll back. SQLite serializes competing writes, and the conditional seat check is re-evaluated by each writer, so requests cannot sell the same remaining seats twice. Sold-out, past, deleted, missing, or insufficient-inventory requests leave both the seat count and booking table unchanged.

### Booking history and cancellation

`GET /api/bookings/me` uses the JWT subject to filter bookings by the current user, returns confirmed and cancelled records newest first, and includes the event's current descriptive fields, the original stored total, and a `can_cancel` flag. Soft-deleted events remain joined to their history rows. A user's role does not grant access to another person's bookings.

`POST /api/bookings/{booking_id}/cancel` allows only the booking owner and only before the event starts. In one transaction, a conditional status update changes `confirmed` to `cancelled`; only if that transition succeeds are the exact booked seats restored. Repeating or racing a cancellation cannot restore seats twice because subsequent requests no longer match the `confirmed` status condition. If seat restoration or commit fails, both the status transition and inventory update roll back. Successful cancellation returns the restored quantity and resulting available-seat count.

`n`n## Optional development seed`n`nSet SEED_ADMIN_EMAIL and SEED_ADMIN_PASSWORD environment variables in a local shell, then run `.\.venv\Scripts\python.exe -m app.seed` from backend/. The seed is repeatable, creates no real credentials, and inserts future sample events in persistent SQLite. Existing administrator accounts and event codes are preserved.`n`n## Testing and TDD

Backend tests use a unique SQLite file under pytest's temporary directory, not the application database. For each feature, tests are written and run first to demonstrate failing behavior (red), committed, then implementation is added and verified (green), followed by refactoring and a rerun. Run the suite from `backend/` with `.venv\Scripts\python.exe -m pytest --cov=app --cov-report=term-missing`.

**Phase 7 test result:** 155 tests passed across database/models, authentication, event administration/search, booking, history, and cancellation suites. The executed coverage report measured 93% statement coverage for `app/`. Frontend behavior is not covered yet.

## Screenshots

No application screenshots exist yet. Add genuine captures under `screenshots/` as UI features are implemented; do not use mockups as evidence of a running app.

## My AI Usage

AI tools were used to help plan the project foundation, prepare initial scaffolding, and explain implementation choices. Update this section with your own accurate account of which tools you used, how you used their suggestions, what you changed or verified yourself, and their impact on your learning. **Please provide your genuine personal reflection before submission; do not present this starter text as your personal reflection.**

## Conversation archive

The `prompts/README.md` explains how to preserve complete ChatGPT and GitHub Copilot exports without editing them. Conversation exports are not generated automatically by this repository setup. Save complete copies from the chat tools into `prompts/` and redact only what the assessment permits before making the repository public.

## Known limitations (Phase 7)

- Frontend is still an initial shell; its booking and admin workflows are not implemented.
- The schema initializer uses `create_all`; a migration workflow has not been added. There is no password reset or account lockout flow yet.
- Screenshots and final assessment reflection remain future work.
