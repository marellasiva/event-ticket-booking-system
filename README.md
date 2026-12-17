# EventHub – Event Ticket Booking System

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
- Automated test reports and TDD Git history.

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

prompts/          AI conversation archives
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
- Add `C:\Program Files\nodejs` to the terminal PATH only if Node.js is not detected.

## Installation

Open a terminal in the repository root.

```powershell
py.exe -3.12 -m venv backend/.venv
backend\.venv\Scripts\python.exe -m pip install -r backend\requirements.txt
Set-Location frontend
npm.cmd install
Set-Location ..
```

## Backend setup

Open a terminal in the repository root.

```powershell
Set-Location .\backend
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
```

Open the backend `.env` file and replace `JWT_SECRET_KEY` with a private random secret of at least 32 characters.

Start the backend server:

```powershell
.\.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Backend API:

```text
http://127.0.0.1:8000
```

Swagger API documentation:

```text
http://127.0.0.1:8000/docs
```

## Frontend setup

Open a separate terminal in the repository root.

```powershell
Set-Location .\frontend
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
npm.cmd run dev -- --host 127.0.0.1
```

Open the application in a browser:

```text
http://127.0.0.1:5173
```

Both the backend and frontend servers must be running.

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

Frontend `frontend/.env.example` contains:

```env
VITE_API_BASE_URL=/api
```

Vite proxies `/api` to `http://127.0.0.1:8000` during development.

Never commit real secrets or `.env` files.

## Database initialization

FastAPI startup calls `initialize_database()` and creates missing SQLAlchemy tables.

The default application database is:

```text
backend/eventhub.db
```

Tests use isolated temporary SQLite files and do not use the application database.

## Administrator account creation

Public registration always creates a USER account.

To create an initial administrator, open a terminal in the repository root and run:

```powershell
Set-Location .\backend
.\.venv\Scripts\python.exe -m app.admin_cli
```

The command prompts for private administrator details and refuses to create a second administrator.

Use the administrator credentials created locally to access the administrator dashboard.

No real administrator credentials are included in the repository.

## Optional sample event creation

Open a terminal in the repository root and run:

```powershell
Set-Location .\backend
.\.venv\Scripts\python.exe -m app.seed
```

The seed uses the actual SQLite database and creates future sample events in repeatable categories.

If an administrator has not already been created, optional local-only administrator environment variables can be configured before running the seed.

```powershell
$env:SEED_ADMIN_EMAIL = 'choose-a-private-development-email@example.com'
$env:SEED_ADMIN_PASSWORD = 'choose-a-private-development-password'
.\.venv\Scripts\python.exe -m app.seed
```

Replace the example values with private development credentials. Do not commit these values.

## API documentation

- Swagger: `http://127.0.0.1:8000/docs`
- OpenAPI JSON: `http://127.0.0.1:8000/openapi.json`

### Mandatory API endpoints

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

#### Register

```json
{
  "full_name": "Example User",
  "email": "user@example.com",
  "password": "<your-private-password>"
}
```

#### Log in

```json
{
  "email": "user@example.com",
  "password": "<your-private-password>"
}
```

#### Create event

```json
{
  "event_code": "EVT-2035-001",
  "name": "Live Jazz Night",
  "venue": "Glasshouse Hall",
  "category": "Music",
  "starts_at": "2035-07-18T19:30:00Z",
  "ticket_price": "1250.00",
  "available_seats": 80
}
```

#### Book tickets

```json
{
  "tickets": 2
}
```

#### Add seats

```json
{
  "seats": 50
}
```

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
- Administrator operations require ADMIN authorization.
- Event codes must be unique.
- Ticket quantities must be positive whole numbers.
- Invalid bookings do not modify seats or create records.
- Past, started, deleted, sold-out and insufficient-seat events cannot be booked.
- Successful bookings store a Decimal ticket-price snapshot total.
- Seat deduction and booking creation commit together.
- Booking history is isolated to the authenticated user.
- Only the owner can cancel before event start.
- Valid cancellation restores the booked seats.
- Repeated cancellation is rejected and duplicate seat restoration is prevented.
- Event soft deletion preserves existing booking history.

## Test-Driven Development approach

The project follows the Red-Green-Refactor development approach.

### Red

Write a test for the expected behavior and execute it to observe the failure.

### Green

Implement the smallest change required to make the test pass.

### Refactor

Improve code structure, readability and maintainability while keeping the tests passing.

The development workflow includes:

1. Write a failing test.
2. Run and observe the failure.
3. Commit the failing test.
4. Implement the smallest fix or feature.
5. Run focused and complete tests.
6. Commit the implementation.
7. Refactor only while tests remain green.

The Git history provides the development record. Final history verification remains necessary before submission.

## Testing instructions

Start each command block in a terminal at the repository root.

### Backend testing

```powershell
Set-Location .\backend
.\.venv\Scripts\python.exe -m pytest -q
```

### Backend testing with coverage and reports

```powershell
Set-Location .\backend
.\.venv\Scripts\python.exe -m pytest -v --cov=app --cov-report=term-missing --cov-report=xml:../reports/backend-coverage.xml --cov-report=html:../reports/backend-coverage-html --junitxml=../reports/backend-test-report.xml
```

### Frontend testing

```powershell
Set-Location .\frontend
npm.cmd test
```

### Frontend testing with JSON report

```powershell
Set-Location .\frontend
npm.cmd exec -- vitest run --reporter=default --reporter=json --outputFile=../reports/frontend-test-report.json
```

### Frontend production build

```powershell
Set-Location .\frontend
npm.cmd run build
```

### Git whitespace verification

Run from the repository root:

```powershell
git diff --check
```

## Actual test results

**Execution date:** 13 December 2026

| Metric | Result |
| --- | --- |
| Backend tests | 163 passed |
| Frontend tests | 30 passed |
| Frontend test files | 11 passed |
| Total automated tests | 193 |
| Total passed | 193 |
| Total failed | 0 |
| Automated test pass rate | 100% |
| Backend statement coverage | 90.45% |
| Production build | Successful |
| Production build duration | 4.48 seconds |

### Backend test results

- Total tests: 163.
- Passed: 163.
- Failed: 0.
- Skipped: 0.
- Statement coverage: 90.45%.
- Execution duration: 22.81 seconds.
- One non-failing Starlette TestClient/HTTPX deprecation warning remains.

### Frontend test results

- Total test files: 11.
- Passed test files: 11.
- Total tests: 30.
- Passed: 30.
- Failed: 0.
- Execution duration: 6.91 seconds.

### Production build results

- Build tool: Vite 6.4.6.
- Build status: Successful.
- Modules transformed: 2329.
- Build duration: 4.48 seconds.
- Output directory: `frontend/dist/`.

| Build artifact | Size | Gzip size |
| --- | --- | --- |
| HTML | 0.60 kB | 0.36 kB |
| CSS | 38.78 kB | 9.54 kB |
| JavaScript | 383.67 kB | 121.95 kB |

### Additional verification

- Git whitespace check passed before the final documentation edits.
- Earlier runtime npm audit reported zero vulnerabilities. The audit was not rerun during the latest verification.
- The frontend text encoding safety test passed.
- All three search filter tests passed.
- Missing event categories were restored.

## Test reports

The following reports contain the actual automated testing results:

- [Backend JUnit XML](reports/backend-test-report.xml)
- [Backend coverage XML](reports/backend-coverage.xml)
- [Backend HTML coverage](reports/backend-coverage-html/index.html)
- [Frontend JSON report](reports/frontend-test-report.json)
- [Full test report](reports/TEST_REPORT.md)
- [Assessment checklist](reports/ASSESSMENT_CHECKLIST.md)

## Application screenshots

Application screenshots saved during development are listed below. Final accuracy and privacy review remain necessary.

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

### AI Tools Used

**GitHub Copilot Agent**

Used for:

- Project setup and architecture.
- Backend and frontend implementation.
- Test planning and implementation.
- Debugging and error resolution.
- API integration.
- Documentation.
- Git commit assistance.

**ChatGPT**

Used for:

- Understanding the assessment requirements.
- Technology selection.
- Development planning.
- Generating structured development prompts.
- Troubleshooting installation and configuration issues.
- Debugging backend and frontend test failures.
- Reviewing test results.
- Documentation and submission guidance.

### Personal Reflection

During the development of EventHub, I learned how a full-stack application connects the frontend, backend and database. I gained practical experience with FastAPI, React, SQLite, JWT authentication and Git version control.

AI helped me understand the assessment requirements and divide the project into manageable development phases. It also helped me troubleshoot installation issues, environment configuration and administrator authentication.

One of the main challenges I encountered was configuring Node.js and resolving environment variable and administrator login issues. I worked through these problems using terminal commands and debugging guidance.

I manually checked the application through the browser, including ticket booking, booking history and administrator login. This helped me understand the importance of verifying application behavior rather than simply relying on AI-generated code.

During final testing, I encountered a backend seed validation failure and frontend text encoding issues. With AI guidance, I corrected these issues and reran the automated tests.

I also reviewed the Git changes and restored missing event categories and their corresponding automated test. This helped me understand the importance of preserving existing functionality and avoiding unnecessary test removal.

This project helped me understand the importance of Test-Driven Development, clean code, secure authentication, automated testing and proper documentation.

In the future, I would like to improve my independent coding and debugging skills, strengthen application security, introduce database migrations and improve automated testing.

## Conversation Archive Status

The `prompts/` directory contains the following AI conversation archives:

| File | Description |
| --- | --- |
| `chatgpt-eventhub.txt` | Manually copied ChatGPT assessment conversation |
| `github-copilot-eventhub.json` | Native GitHub Copilot Agent conversation export |
| `README.md` | AI conversation archive documentation |

These archives document AI-assisted planning, development, debugging and submission preparation.

The archives have been saved locally. Final completeness verification and privacy review are required before submission.

Credentials, secrets, personal information and permitted local paths must be redacted without altering the remaining conversation content.

## Git history and co-authorship

The repository is initialized on the `main` branch.

Earlier development records describe test-first and implementation commits with AI co-author trailers.

AI-assisted commits use the appropriate co-author attribution.

GitHub Copilot:

```text
Co-authored-by: GitHub Copilot <AI@users.noreply.github.com>
```

ChatGPT:

```text
Co-authored-by: ChatGPT <AI@users.noreply.github.com>
```

Final Git history and co-authorship verification remain pending.

The existing development history should be preserved without rewriting or backdating commits.

## Known limitations

- Exact physical mobile and tablet device-size screenshots should receive final manual confirmation.
- HttpOnly cookie authentication would provide additional security hardening compared with browser-session token storage.
- The schema uses SQLAlchemy `create_all`; no Alembic migration workflow is configured.
- Password reset and account lockout are outside the current scope.
- One non-failing Starlette TestClient/HTTPX deprecation warning remains.
- Additional regression checks for preserving seat inventory and deleted-event status during reseeding are recommended.
- Final manual verification of administrator search and event-management workflows remains necessary.
- No real payment processing is implemented because it is not required by the assessment.
- No production deployment is configured.

## Repository cleanliness

The `.gitignore` excludes:

- Python virtual environments.
- Node.js dependencies.
- Python cache files.
- Environment files.
- SQLite database files.
- Frontend build output.
- Temporary test output.

Required screenshots and reports are retained in the repository.

Do not commit:

- `.env` files.
- Real user or administrator credentials.
- JWT secrets.
- API keys.
- Private personal information.
- Virtual environments.
- `node_modules`.
- Local database files.
- Preview credentials.

## Conclusion

EventHub provides a full-stack event discovery and ticket booking solution with persistent database storage, JWT authentication, role-based authorization, event management, ticket reservation and booking cancellation.

The latest automated verification completed successfully with:

- 163 passing backend tests.
- 30 passing frontend tests.
- 193 total passing automated tests.
- Zero automated test failures.
- 90.45% backend statement coverage.
- Successful frontend production build.

The project demonstrates the use of full-stack development, automated testing, database management, API integration, responsive user interfaces and AI-assisted software development.

Final manual functionality checks, repository verification and submission privacy checks remain necessary before submission.
## Developer Profile

GitHub: https://github.com/marellasiva
