# EventHub · Event ticket booking

**Marella Siva** · Python / FastAPI · SQLAlchemy / SQLite · React / Vite / Tailwind CSS

Find an upcoming event, reserve tickets and cancel before the event starts. Administrators manage listings and add seats. The API checks the price, inventory and user permissions for each reservation.

![Customer dashboard with event search and filters](screenshots/03-user-dashboard.png)

| Reserve tickets | Manage inventory |
| --- | --- |
| ![Ticket quantity and calculated total](screenshots/05-ticket-booking.png) | ![Admin overview with event and seat counts](screenshots/09-admin-dashboard.png) |

[Booking history](screenshots/07-my-bookings.png) · [Cancellation](screenshots/08-cancelled-booking.png) · [API documentation preview](screenshots/14-swagger-api.png) · [All screenshots](screenshots/)

## What happens when two people try to book the last seat?

The [booking service](backend/app/services/bookings.py) checks availability and deducts tickets in one conditional database update. It only updates a future, active event with enough seats. If two customers request the last seat, the first successful transaction leaves zero seats for the second update. The reservation and inventory change commit together.

A customer can only view their own bookings. Cancelling an eligible reservation restores the tickets. See the [booking tests](backend/tests/integration/test_booking_api.py) and [cancellation tests](backend/tests/integration/test_booking_cancellation_api.py).

## Run on Windows

Use Python 3.12, Node.js 24 and npm. Open two Command Prompt windows in the extracted folder containing this README.

### 1. Start the API

Run these commands once for a fresh local setup. The generated JWT secret stays in a local file. Keep that file private.

```bat
cd backend
py -3.12 -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe -c "import pathlib,secrets; p=pathlib.Path('.env'); p.exists() or p.write_text('JWT_SECRET_KEY='+secrets.token_hex(32))"
.venv\Scripts\python.exe -m app.seed
.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Keep this window open. View the [interactive API docs](http://127.0.0.1:8000/docs). For later sessions, start the server with the last command from the backend folder. See [optional settings](backend/.env.example).

### 2. Start the frontend

In the second window run

```bat
cd frontend
npm ci
npm run dev
```

Open [EventHub](http://localhost:5173). Vite forwards requests under `/api` to FastAPI on port 8000.

### 3. Try the booking flow

1. Register a customer account and sign in.
2. Search for a future event with at least two available seats. Note the count.
3. Reserve two tickets and check the total in **My bookings**.
4. Cancel the reservation and check that the two seats return to inventory.

To create the first administrator, open another terminal in the backend folder and run `.venv\Scripts\python.exe -m app.admin_cli`. Follow the prompts, then sign in with that account to manage events. Public registration creates customer accounts only.

## Verification

| Folder | Command | Result for this snapshot |
| --- | --- | --- |
| backend | `.venv\Scripts\python.exe -m pytest -q` | 163 passed, one Starlette TestClient deprecation warning |
| frontend | `npm test` | 30 passed across 11 files |
| frontend | `npm run build` | Production bundle built successfully |

[API routes](backend/app/routers/) · [Database models](backend/app/models/) · [React pages](frontend/src/pages/) · [Frontend API clients](frontend/src/services/)

## Scope and credits

EventHub handles reservations without collecting payments. It uses a local SQLite database. The frontend build needs a running API for bookings.

Developed by Marella Siva for the Incubyte Software Craftsperson Apprenticeship assessment. GitHub Copilot and ChatGPT assisted with planning, implementation, debugging and documentation. This portfolio copy excludes conversation exports and generated assessment reports.
