# EventHub – Event Ticket Booking System

EventHub is a full-stack event discovery and ticket booking application being built for the Incubyte Software Craftsperson Apprenticeship assessment. It will provide a FastAPI API and a React single-page application backed by persistent SQLite storage.

> **Development status:** Phase 1 (project foundation). Authentication, event management, bookings, and the complete frontend are planned for later phases and are not implemented yet.

## Planned features

- User registration and JWT login with USER/ADMIN authorization.
- Admin-managed events, inventory, and event search/filtering.
- Transaction-safe ticket reservations, booking history, and cancellation.
- Responsive React interface connected to the API.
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

1. From the repository root, create a virtual environment: `py -3.12 -m venv backend/.venv`.
2. Install dependencies: `backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt`.
3. Copy `backend/.env.example` to `backend/.env` and set `JWT_SECRET_KEY` to a long, random local secret. Never commit `.env`.
4. Start the API from `backend/` with `.venv\Scripts\python.exe -m uvicorn app.main:app --reload`.
5. Once implemented, interactive API docs will be at `http://127.0.0.1:8000/docs`.

SQLite is configured as a persistent file database (`eventhub.db`); it is not an in-memory application database. The database file is ignored by Git. Schema and connection setup will be added in Phase 2.

### Frontend

From `frontend/`, install packages with `npm.cmd install` and start the development server with `npm.cmd run dev`. The Vite client will be configured to use the local API as backend integration is implemented.

### Admin account

Admin provisioning is not implemented yet. Phase 3/4 will document a safe development-only way to create an administrator; do not rely on a hard-coded password or public registration privilege escalation.

## API

The planned API contract includes:

| Method | Path | Access |
| --- | --- | --- |
| POST | `/api/auth/register` | Public |
| POST | `/api/auth/login` | Public |
| POST | `/api/events` | Admin |
| GET | `/api/events` | Authenticated |
| GET | `/api/events/search` | Authenticated |
| PUT | `/api/events/{id}` | Admin |
| DELETE | `/api/events/{id}` | Admin |
| POST | `/api/events/{id}/book` | Authenticated |
| POST | `/api/events/{id}/add-seats` | Admin |
| GET | `/api/bookings/me` | Authenticated |
| POST | `/api/bookings/{id}/cancel` | Authenticated, owner only |

Endpoints are planned and are not available in Phase 1.

## Testing and TDD

Backend tests will use an isolated test database, not the application database. For each feature, tests will be written and run first to demonstrate the failing behavior (red), committed, then implementation will be added and verified (green), followed by refactoring and a rerun. Run the suite from `backend/` with `.venv\Scripts\python.exe -m pytest --cov=app --cov-report=term-missing` once tests exist.

**Phase 1 test result:** No application tests exist yet, so no test pass rate or coverage is claimed. Actual test output will be recorded after executing tests in later phases.

## Screenshots

No application screenshots exist yet. Add genuine captures under `screenshots/` as UI features are implemented; do not use mockups as evidence of a running app.

## My AI Usage

AI tools were used to help plan the project foundation, prepare initial scaffolding, and explain implementation choices. Update this section with your own accurate account of which tools you used, how you used their suggestions, what you changed or verified yourself, and their impact on your learning. **Please provide your genuine personal reflection before submission; do not present this starter text as your personal reflection.**

## Conversation archive

The `prompts/README.md` explains how to preserve complete ChatGPT and GitHub Copilot exports without editing them. Conversation exports are not generated automatically by this repository setup. Save complete copies from the chat tools into `prompts/` and redact only what the assessment permits before making the repository public.

## Known limitations (Phase 1)

- API routes, persistence/model setup, authentication, and business rules are not implemented.
- Frontend is an initial shell; no booking or admin workflow is available.
- No test run or coverage result is available yet.
- Admin account creation, screenshots, and final assessment reflection remain future work.
