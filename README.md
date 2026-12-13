# EventHub – Event Ticket Booking System

EventHub is a full-stack event discovery and ticket booking application being built for the Incubyte Software Craftsperson Apprenticeship assessment. It will provide a FastAPI API and a React single-page application backed by persistent SQLite storage.

> **Development status:** Phase 3 complete (registration, login, and JWT authentication). Event workflows, booking operations, and the complete frontend are planned for later phases and are not implemented yet.

## Planned features

- User registration and JWT login with USER/ADMIN authorization.
- Admin-managed events, inventory, and event search/filtering.
- Transaction-safe ticket reservations, booking history, and cancellation.
- Responsive React interface connected to the API.
- Persistent SQLite configuration and relational User, Event, and Booking models.
- Argon2id password hashing, bearer JWT authentication, and USER/ADMIN authorization dependencies.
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

The relational model has three entities: each User can have many Bookings; each Event can have many Bookings; each Booking refers to exactly one User and one Event. Email and event code are unique, and foreign keys/check constraints protect references, positive whole ticket quantities, nonnegative totals/seats, and monetary values. Prices use `Decimal`/`NUMERIC`, and event/booking timestamps are stored and returned as timezone-aware UTC instants. Booking operations will be added in a later phase.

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
| POST | `/api/events` | Admin |
| GET | `/api/events` | Authenticated |
| GET | `/api/events/search` | Authenticated |
| PUT | `/api/events/{id}` | Admin |
| DELETE | `/api/events/{id}` | Admin |
| POST | `/api/events/{id}/book` | Authenticated |
| POST | `/api/events/{id}/add-seats` | Admin |
| GET | `/api/bookings/me` | Authenticated |
| POST | `/api/bookings/{id}/cancel` | Authenticated, owner only |

Authentication endpoints are implemented. The event and booking endpoints remain planned. In Swagger, use `POST /api/auth/register` with `full_name`, `email`, and `password`, then `POST /api/auth/login` with the same credentials. Login returns a bearer JWT with a configurable lifetime. The token carries the user ID and standard issue/expiry/issuer claims; protected requests verify it and look up the user's current role in SQLite. Role dependencies allow only `ADMIN` for administrative operations and return 403 for a regular user. Registration and login do not accept role assignment. Swagger UI currently has no protected production endpoint to authorize; those arrive with the protected event/booking API phases.

## Testing and TDD

Backend tests use a unique SQLite file under pytest's temporary directory, not the application database. For each feature, tests are written and run first to demonstrate failing behavior (red), committed, then implementation is added and verified (green), followed by refactoring and a rerun. Run the suite from `backend/` with `.venv\Scripts\python.exe -m pytest --cov=app --cov-report=term-missing`.

**Phase 3 test result:** 47 tests passed across registration/login/authentication and the Phase 2 database/model suites. The executed coverage report measured 87% statement coverage for `app/`. No event/booking API or frontend behavior is covered yet.

## Screenshots

No application screenshots exist yet. Add genuine captures under `screenshots/` as UI features are implemented; do not use mockups as evidence of a running app.

## My AI Usage

AI tools were used to help plan the project foundation, prepare initial scaffolding, and explain implementation choices. Update this section with your own accurate account of which tools you used, how you used their suggestions, what you changed or verified yourself, and their impact on your learning. **Please provide your genuine personal reflection before submission; do not present this starter text as your personal reflection.**

## Conversation archive

The `prompts/README.md` explains how to preserve complete ChatGPT and GitHub Copilot exports without editing them. Conversation exports are not generated automatically by this repository setup. Save complete copies from the chat tools into `prompts/` and redact only what the assessment permits before making the repository public.

## Known limitations (Phase 3)

- Event/booking API routes, migrations, and booking business operations are not implemented.
- Frontend is an initial shell; no booking or admin workflow is available.
- The schema initializer uses `create_all`; a migration workflow has not been added. There is no password reset or account lockout flow yet.
- Screenshots and final assessment reflection remain future work.
