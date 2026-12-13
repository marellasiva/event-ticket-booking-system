# EventHub â€“ Event Ticket Booking System

**Author:** Marella Siva

EventHub is a full-stack event discovery and ticket booking application built for the Incubyte Software Craftsperson Apprenticeship assessment. It combines a FastAPI and SQLAlchemy backend with a responsive React, Vite, Tailwind CSS, and Axios frontend.

## Project overview

Users can register, sign in, discover upcoming events, search and filter events, reserve tickets, review booking history, and cancel eligible reservations. Administrators can create, edit, soft-delete, and replenish event inventory.

The backend remains the final authority for authentication, role authorization, event start time, ticket price, and available-seat inventory.

## Problem statement

Event booking should provide a simple customer experience and reliable inventory control. EventHub centralizes event discovery and reservation while preserving booking totals, preventing overselling, isolating booking history by user, and restoring seats after valid cancellation.

## Key features

- JWT authentication and Argon2id password hashing.
- USER and ADMIN role authorization.
- Persistent SQLite database with SQLAlchemy relationships.
- Event CRUD, soft deletion and seat replenishment.
- Upcoming-event listing and combined search/filter operations.
- Transactional ticket booking and oversell prevention.
- Owner-isolated booking history and cancellation.
- Responsive React interface with loading, error, empty, confirmation and toast states.
- Actual test reports and genuine TDD Git history.

## User functionality

- Register and sign in.
- View upcoming events, including sold-out events.
- Search by event name, venue, category, date range and price range.
- Select an event and choose a positive whole-number ticket quantity.
- View the dynamic total and confirm a booking.
- View confirmed and cancelled booking history.
- Cancel eligible bookings before the event starts.

## Administrator functionality

- Log in through an administrator account.
- View actual event, seat, sold-out and category statistics.
- Create, edit and soft-delete events.
- Add positive whole-number seats to an event.
- Search and manage event records.

## Technology stack

| Area | Technologies |
| --- | --- |
| Backend | Python 3.12.10, FastAPI, SQLAlchemy 2, SQLite, PyJWT, pwdlib/Argon2 |
| Frontend | React 19, Vite 6, Tailwind CSS 4, React Router DOM, Axios, Lucide React |
| Testing | pytest, pytest-cov, HTTPX, Vitest, React Testing Library, jsdom |
| Tooling | Git, npm, Windows PowerShell |

## System architecture

```mermaid
flowchart LR
    R[React Frontend] -->|HTTP and JSON| A[Axios API Client]
    A -->|Vite proxy or VITE_API_BASE_URL| F[FastAPI Backend]
    F -->|JWT validation| J[Authentication and Role Authorization]
    J --> F
    F -->|SQLAlchemy ORM| D[SQLite Database]
```

React routes improve navigation and presentation, but FastAPI dependencies remain the security authority for protected and administrator operations.

## Database design

```mermaid
erDiagram
    USER ||--o{ BOOKING : creates
    EVENT ||--o{ BOOKING : receives

    USER {
        integer id PK
        string full_name
        string email UK
        string password_hash
        string role
    }

    EVENT {
        integer id PK
        string event_code UK
        string name
        string venue
        string category
        datetime starts_at
        decimal ticket_price
        integer available_seats
        boolean is_deleted
    }

    BOOKING {
        integer id PK
        integer user_id FK
        integer event_id FK
        integer ticket_quantity
        decimal total_price
        datetime created_at
        string status
    }
```

- `User.email` is unique.
- `Event.event_code` is unique.
- Booking rows reference exactly one user and one event.
- Event deletion is soft deletion, preserving booking history.
- Ticket prices use Decimal/NUMERIC values and booking totals are stored snapshots.
- Timestamps are timezone-aware UTC values.

## Project folder structure

```text
backend/
  app/
    core/         configuration, security and role dependencies
    models/       SQLAlchemy User, Event and Booking models
    routers/      authentication, event and booking routes
    schemas/      Pydantic request/response schemas
    services/     business logic and repeatable seed
    main.py       FastAPI application and CORS setup
    seed.py       development seed entrypoint
  tests/          unit and integration tests
  requirements.txt
  .env.example
frontend/
  src/
    components/   reusable UI components
    context/      authentication and notifications
    layouts/      user and administrator layouts
    pages/        login, registration, dashboard and admin pages
    services/     Axios API modules
    test/         frontend test setup
    utils/        frontend utilities
  package.json
  vite.config.js
  .env.example
prompts/          conversation archive status and exports
reports/          actual test and coverage reports
screenshots/      actual application screenshots
README.md
.gitignore
```

## Prerequisites

- Python 3.12.10.
- Node.js v26.15.0 and npm 11.21.3 or compatible versions.
- Git.
- Windows PowerShell.
- Use `npm.cmd` and `npx.cmd`; do not change PowerShell execution policy.
- Add `C:\Program Files\nodejs` to a terminal `PATH` only if Node.js is not detected.

## Installation

```powershell
py.exe -3.12 -m venv backend/.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
Set-Location frontend
npm.cmd install
```

## Backend setup

```powershell
Set-Location C:\Users\gobbi\Desktop\Projects\event-ticket-booking-system\backend
Copy-Item .env.example .env
# Replace JWT_SECRET_KEY with a private secret of at least 32 characters.
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

API: `http://127.0.0.1:8000`
Swagger: `http://127.0.0.1:8000/docs`

## Frontend setup

```powershell
Set-Location C:\Users\gobbi\Desktop\Projects\event-ticket-booking-system\frontend
Copy-Item .env.example .env
npm.cmd run dev -- --host 127.0.0.1
```

Frontend: `http://127.0.0.1:5173`

## Environment variables

Backend `backend/.env.example` contains:

- `APP_ENV`
- `DATABASE_URL`
- `JWT_SECRET_KEY`
- `JWT_ALGORITHM`
- `ACCESS_TOKEN_EXPIRE_MINUTES`
- `CORS_ORIGINS`
- `SEED_ADMIN_EMAIL`
- `SEED_ADMIN_PASSWORD`

Frontend `frontend/.env.example` contains `VITE_API_BASE_URL=/api`. Vite proxies `/api` to `http://127.0.0.1:8000` during development.

Never commit real secrets or `.env` files.

## Database initialization

FastAPI startup calls `initialize_database()` and creates missing SQLAlchemy tables. The default application database is `backend/eventhub.db`. Tests use isolated temporary SQLite files and do not use the application database.

## Administrator account creation

Public registration always creates a USER. Create an initial administrator with:

```powershell
Set-Location C:\Users\gobbi\Desktop\Projects\event-ticket-booking-system\backend
.\.venv\Scripts\python.exe -m app.admin_cli
```

The command prompts for private administrator details and refuses to create a second administrator.

## Optional sample event creation

Set local-only environment variables, then run:

```powershell
Set-Location C:\Users\gobbi\Desktop\Projects\event-ticket-booking-system\backend
$env:SEED_ADMIN_EMAIL = 'choose-a-private-development-email@example.com'
$env:SEED_ADMIN_PASSWORD = 'choose-a-private-development-password'
.\.venv\Scripts\python.exe -m app.seed
```

The seed uses the actual SQLite database and creates future sample events in repeatable categories.

## API documentation

- Swagger: `http://127.0.0.1:8000/docs`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`

| Method | Endpoint | Authorization | Purpose |
| --- | --- | --- | --- |
| POST | `/api/auth/register` | Public | Create a USER account |
| POST | `/api/auth/login` | Public | Return a JWT access token |
| POST | `/api/events` | Admin JWT | Create an event |
| GET | `/api/events` | Authenticated JWT | List upcoming events |
| GET | `/api/events/search` | Authenticated JWT | Search upcoming events |
| PUT | `/api/events/{event_id}` | Admin JWT | Update an event |
| DELETE | `/api/events/{event_id}` | Admin JWT | Soft-delete an event |
| POST | `/api/events/{event_id}/book` | Authenticated JWT | Book tickets |
| POST | `/api/events/{event_id}/add-seats` | Admin JWT | Add available seats |
| GET | `/api/bookings/me` | Authenticated JWT | View own booking history |
| POST | `/api/bookings/{booking_id}/cancel` | Authenticated owner | Cancel and restore seats |

### Example requests

Register:

```json
{"full_name":"Marella Siva","email":"marella@example.com","password":"PrivatePassphrase93"}
```

Log in:

```json
{"email":"marella@example.com","password":"PrivatePassphrase93"}
```

Create event:

```json
{"event_code":"EVT-2035-001","name":"Live Jazz Night","venue":"Glasshouse Hall","category":"Music","starts_at":"2035-07-18T19:30:00Z","ticket_price":"1250.00","available_seats":80}
```

Book: `{"tickets":2}`
Add seats: `{"seats":50}`

### Search filters

`GET /api/events/search` accepts:

- `name`: partial case-insensitive event-name match.
- `venue`: partial case-insensitive venue match.
- `category`: exact case-insensitive category match.
- `start_date`: inclusive UTC start date in `YYYY-MM-DD` format.
- `end_date`: inclusive UTC end date in `YYYY-MM-DD` format.
- `min_price`: inclusive minimum ticket price.
- `max_price`: inclusive maximum ticket price.

Example:

```text
/api/events/search?category=Concert&min_price=100&max_price=1000
```

## Mandatory business rules

- Public registration always assigns USER.
- Event codes must be unique.
- Ticket quantities must be positive whole numbers.
- Invalid bookings do not modify seats or create records.
- Past, started, deleted, sold-out and insufficient-seat events cannot be booked.
- Successful bookings store a Decimal ticket-price snapshot total.
- Seat deduction and booking creation commit together.
- Booking history is isolated to the authenticated user.
- Only the owner can cancel before event start.
- Repeated cancellation is rejected and duplicate seat restoration is prevented.

## Test-Driven Development approach

The project preserves test-first commits and implementation commits:

1. Write a failing test.
2. Run and observe the failure.
3. Commit the failing test.
4. Implement the smallest fix or feature.
5. Run focused and complete tests.
6. Commit the implementation.
7. Refactor only while tests remain green.

## Testing instructions

Backend:

```powershell
Set-Location C:\Users\gobbi\Desktop\Projects\event-ticket-booking-system\backend
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pytest --cov=app --cov-report=term-missing
```

Frontend:

```powershell
Set-Location C:\Users\gobbi\Desktop\Projects\event-ticket-booking-system\frontend
npm.cmd test
npm.cmd run build
```

## Actual test results

- Backend: 161 tests passed, 0 failed, 0 skipped.
- Backend coverage: 90% statement coverage.
- Frontend: 28 tests passed, 0 failed.
- Frontend production build: passed.
- Runtime npm audit: 0 vulnerabilities.
- One non-failing Starlette TestClient/HTTPX deprecation warning remains.

Actual reports:

- [Backend JUnit XML](reports/backend-test-report.xml)
- [Backend coverage XML](reports/backend-coverage.xml)
- [Backend HTML coverage](reports/backend-coverage-html/index.html)
- [Frontend JSON report](reports/frontend-test-report.json)
- [Full test report](reports/TEST_REPORT.md)
- [Assessment checklist](reports/ASSESSMENT_CHECKLIST.md)

## Application screenshots

Genuine screenshots captured from the running application:

| Page | Screenshot |
| --- | --- |
| Login | ![Login](screenshots/01-login.png) |
| Registration | ![Registration](screenshots/02-register.png) |
| User dashboard | ![User dashboard](screenshots/03-user-dashboard.png) |
| Search and filtering | ![Search](screenshots/04-search-filters.png) |
| Ticket booking | ![Ticket booking](screenshots/05-ticket-booking.png) |
| Booking confirmation | ![Booking confirmation](screenshots/06-booking-confirmation.png) |
| My bookings | ![My bookings](screenshots/07-my-bookings.png) |
| Cancelled booking | ![Cancelled booking](screenshots/08-cancelled-booking.png) |
| Admin dashboard | ![Admin dashboard](screenshots/09-admin-dashboard.png) |
| Add event | ![Add event](screenshots/10-add-event.png) |
| Edit event | ![Edit event](screenshots/11-edit-event.png) |
| Add seats | ![Add seats](screenshots/12-add-seats.png) |
| Mobile view | ![Mobile view](screenshots/13-mobile-view.png) |
| Swagger | ![Swagger API](screenshots/14-swagger-api.png) |

## My AI Usage

GitHub Copilot Agent was used for project setup, phase planning, architecture assistance, backend and frontend implementation, test planning, debugging, API integration, documentation, report generation, screenshot workflows and Git commit assistance.

ChatGPT was used in the planning context to provide the original assessment requirements and organize the development phases.

AI-generated code was not treated as verified until it was inspected, tests were run, browser behavior was checked and repository changes were reviewed.

Please provide a genuine personal reflection covering what you learned, how AI helped, what difficulties you encountered, how you reviewed AI-generated code, how you verified functionality and what you would improve in the future.

## Conversation archive status

The `prompts/` directory currently contains only a README reminder. No complete ChatGPT or GitHub Copilot Agent conversation export is verified in the repository.

Before public submission, add complete original exports or valid public share links for:

- The original master prompt.
- Phase 1 through Phase 11 conversations.
- Additional debugging conversations.
- ChatGPT and GitHub Copilot conversations.
- Phase 12 and later submission work.

Do not summarize or convert native exports. Redact credentials, personal information and permitted local paths only.

## Git history and co-authorship

The repository is initialized on `main` and contains descriptive test-first and implementation commits. GitHub Copilot co-author trailers are present. Later commits include both GitHub Copilot and ChatGPT co-author trailers. The existing history has not been rewritten or backdated.

## Known limitations

- Exact physical device-size screenshots should receive final manual confirmation.
- HttpOnly cookie authentication would be stronger than browser-session token storage.
- The schema uses SQLAlchemy `create_all`; no Alembic migration workflow is configured.
- Password reset and account lockout are outside the current scope.
- No real payment processing is implemented.
- No deployment is configured.

## Repository cleanliness

The `.gitignore` excludes virtual environments, Node dependencies, Python caches, environment files, SQLite databases, frontend build output and temporary test output. Required screenshots and reports are not ignored.

Do not commit `.env` files, real credentials, JWT secrets, API keys, personal data, virtual environments, `node_modules`, local database files or preview credentials.
