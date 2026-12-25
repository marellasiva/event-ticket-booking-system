<h1 align="center">🎟️ EventHub</h1>

<h3 align="center">Full-Stack Event Ticket Booking System</h3>

<p align="center">
  Discover Events • Reserve Tickets • Manage Bookings
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.12-3776AB?style=for-the-badge&logo=python&logoColor=white" alt="Python"/>
  <img src="https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white" alt="FastAPI"/>
  <img src="https://img.shields.io/badge/React-19-61DAFB?style=for-the-badge&logo=react&logoColor=black" alt="React"/>
  <img src="https://img.shields.io/badge/SQLite-003B57?style=for-the-badge&logo=sqlite&logoColor=white" alt="SQLite"/>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Tailwind_CSS-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white" alt="Tailwind CSS"/>
  <img src="https://img.shields.io/badge/SQLAlchemy-Database_ORM-red?style=flat-square" alt="SQLAlchemy"/>
  <img src="https://img.shields.io/badge/JWT-Authentication-000000?style=flat-square&logo=jsonwebtokens" alt="JWT"/>
  <img src="https://img.shields.io/badge/Tests-193_Passed-success?style=flat-square" alt="193 Tests Passed"/>
</p>

<p align="center">
  <a href="#-application-screenshots">Screenshots</a> •
  <a href="#-system-architecture">Architecture</a> •
  <a href="#-installation-and-setup">Installation</a> •
  <a href="#-testing-and-quality-assurance">Testing</a>
</p>

---

## 📌 Project Overview

**EventHub** is a full-stack event ticket booking application that allows users to discover upcoming events, reserve tickets, manage bookings and cancel eligible reservations.

The application includes a dedicated administrator dashboard for event management, ticket inventory control and event monitoring.

The backend is developed using **Python, FastAPI, SQLAlchemy and SQLite**, while the frontend is built with **React, Vite and Tailwind CSS**.

The project focuses on REST API development, authentication, role-based authorization, database transactions, inventory consistency and automated testing.

---

## 📸 Application Screenshots

### 🏠 Customer Dashboard

![Customer Dashboard](screenshots/03-user-dashboard.png)

### 🔐 Authentication

| Login Page | Registration Page |
|---|---|
| ![Login](screenshots/01-login.png) | ![Registration](screenshots/02-register.png) |

### 🔍 Event Discovery

![Search and Filters](screenshots/04-search-filters.png)

### 🎫 Ticket Booking

| Ticket Reservation | Booking Confirmation |
|---|---|
| ![Ticket Booking](screenshots/05-ticket-booking.png) | ![Booking Confirmation](screenshots/06-booking-confirmation.png) |

### 📋 Booking Management

| My Bookings | Cancelled Booking |
|---|---|
| ![My Bookings](screenshots/07-my-bookings.png) | ![Cancelled Booking](screenshots/08-cancelled-booking.png) |

### 🛠️ Administrator Dashboard

![Admin Dashboard](screenshots/09-admin-dashboard.png)

### 📅 Event Management

| Create Event | Edit Event |
|---|---|
| ![Create Event](screenshots/10-add-event.png) | ![Edit Event](screenshots/11-edit-event.png) |

### 🪑 Seat Inventory Management

![Add Seats](screenshots/12-add-seats.png)

### 📱 Mobile View

<p align="center">
  <img src="screenshots/13-mobile-view.png" width="350" alt="EventHub Mobile View"/>
</p>

### 📖 Swagger API Documentation

![Swagger API](screenshots/14-swagger-api.png)

---

## ✨ Key Features

### 👤 Customer Features

- User registration and login
- JWT-based authentication
- Browse upcoming events
- Search events by name and venue
- Filter events by category
- Filter events by date and price range
- View available ticket inventory
- Select ticket quantity
- Dynamic booking price calculation
- Confirm ticket reservations
- View personal booking history
- Cancel eligible bookings
- View confirmed and cancelled booking status

### 👨‍💼 Administrator Features

- Administrator authentication
- Dedicated administration dashboard
- Create new events
- Update existing events
- Soft-delete events
- Manage seat availability
- Add additional seats
- Monitor event inventory
- View sold-out events
- Search and manage event records

### 🔐 Authentication and Authorization

- JWT access tokens
- Argon2id password hashing
- Role-based access control
- Protected API endpoints
- Backend request validation
- User-specific booking access
- Environment-based configuration

### 🎨 Frontend Features

- Responsive user interface
- Reusable React components
- Loading indicators
- Error handling
- Empty-state messages
- Confirmation dialogs
- Toast notifications
- Form validation

---

## 🛠️ Technology Stack

<p align="center">
  <img src="https://skillicons.dev/icons?i=python,fastapi,react,js,html,css,tailwind,vite,sqlite,git,github,vscode" alt="Technology Stack"/>
</p>

| Category | Technologies |
|---|---|
| Programming Languages | Python, JavaScript |
| Frontend | React 19 |
| Backend | FastAPI |
| Database | SQLite |
| ORM | SQLAlchemy 2 |
| API Architecture | REST API |
| Authentication | JWT, PyJWT |
| Password Hashing | Argon2id |
| Data Validation | Pydantic |
| Frontend Styling | Tailwind CSS |
| HTTP Client | Axios |
| Frontend Routing | React Router |
| Icons | Lucide React |
| Backend Server | Uvicorn |
| Build Tool | Vite |
| Backend Testing | Pytest, HTTPX |
| Frontend Testing | Vitest, React Testing Library |
| API Documentation | Swagger UI |
| Version Control | Git, GitHub |

---

## 🏗️ System Architecture

EventHub follows a layered architecture that separates the user interface, API routing, business logic and database operations.

```mermaid
flowchart TD
    A[Customer] --> C[React Frontend]
    B[Administrator] --> C
    C --> D[Axios HTTP Client]
    D --> E[FastAPI REST API]
    E --> F[Authentication and Authorization]
    F --> G[Business Logic]
    G --> H[SQLAlchemy ORM]
    H --> I[(SQLite Database)]
```

### Architecture Layers

| Layer | Responsibility |
|---|---|
| Presentation Layer | React components and user interaction |
| API Layer | HTTP requests and responses |
| Authentication Layer | Identity verification and permissions |
| Service Layer | Booking and event business rules |
| Data Access Layer | SQLAlchemy database operations |
| Database Layer | Persistent application data |

---

## 🗄️ Database Design

The application uses three primary entities to manage customers, events and ticket reservations.

```mermaid
erDiagram
    USER ||--o{ BOOKING : creates
    EVENT ||--o{ BOOKING : receives

    USER {
        int id PK
        string email
        string password_hash
        string role
    }

    EVENT {
        int id PK
        string name
        string venue
        datetime starts_at
        decimal price
        int available_seats
    }

    BOOKING {
        int id PK
        int user_id FK
        int event_id FK
        int tickets
        decimal total_price
        string status
    }
```

*The diagram presents a simplified conceptual view of the database.*

### Database Entities

| Entity | Purpose |
|---|---|
| Users | Stores user accounts, credentials and roles |
| Events | Stores event information, pricing and seat availability |
| Bookings | Stores ticket reservations and booking status |

### Relationships

- One user can create multiple bookings.
- One event can receive multiple bookings.
- Each booking belongs to a user and an event.

---

## ⚙️ Booking Workflow

```mermaid
flowchart TD
    A[User Login] --> B[Browse Events]
    B --> C[Select Event]
    C --> D[Choose Ticket Quantity]
    D --> E[Validate Booking Request]
    E --> F{Sufficient Seats?}

    F -->|Yes| G[Reserve Seats]
    F -->|No| H[Display Availability Error]

    G --> I[Create Booking]
    I --> J[Commit Transaction]
    J --> K[Booking Confirmation]

    K --> L[My Bookings]
    L --> M{Cancel Eligible Booking?}

    M -->|Yes| N[Restore Seat Inventory]
    N --> O[Mark Booking Cancelled]
    M -->|No| P[Keep Booking Confirmed]
```

---

## 💡 Engineering Highlights

### 1. Preventing Ticket Overselling

One of the main challenges in an event booking application is handling multiple users attempting to reserve the same remaining seats.

EventHub uses a conditional database update to validate seat availability and deduct tickets within a transaction.

The simplified reservation logic is illustrated below.

```sql
UPDATE events
SET available_seats = available_seats - :tickets
WHERE id = :event_id
AND available_seats >= :tickets;
```

The actual implementation also checks event timing and deletion status.

The booking record and inventory changes are committed together.

**Example**

| Description | Value |
|---|---|
| Available seats | 2 |
| Customer A requests | 2 |
| Customer B requests | 2 |
| Successful reservations | 1 |
| Remaining seats | 0 |

The second reservation cannot deduct tickets when insufficient seats remain.

[View Booking Service Implementation](backend/app/services/bookings.py)

### 2. Transactional Booking

The booking service coordinates the following operations.

- Validate the requested ticket quantity.
- Check event availability.
- Verify sufficient inventory.
- Deduct available seats.
- Calculate the total booking price.
- Create the booking record.
- Commit the database transaction.

### 3. Booking Cancellation

Eligible cancellations restore reserved seats to the event inventory.

- Users can cancel their own eligible bookings.
- Cancelled bookings cannot be cancelled again.
- Events that have already started are restricted from cancellation.
- Booking history retains cancelled reservations.

### 4. Role-Based Access Control

| Functionality | Customer | Administrator |
|---|---|---|
| Customer registration | ✅ | Created separately |
| Login | ✅ | ✅ |
| Customer booking workflow | ✅ | Role dependent |
| Personal booking history | ✅ | Role dependent |
| Create events | ❌ | ✅ |
| Update events | ❌ | ✅ |
| Delete events | ❌ | ✅ |
| Add seats | ❌ | ✅ |
| Administrator dashboard | ❌ | ✅ |

### 5. Server-Side Price Calculation

Booking totals are calculated using the event price stored in the database.

This ensures that the backend controls the final reservation amount.

---

## 📂 Project Structure

```text
event-ticket-booking-system/
│
├── backend/
│   ├── app/
│   │   ├── core/
│   │   ├── models/
│   │   ├── routers/
│   │   ├── schemas/
│   │   ├── services/
│   │   ├── admin_cli.py
│   │   ├── database.py
│   │   ├── main.py
│   │   └── seed.py
│   │
│   ├── tests/
│   │   ├── integration/
│   │   └── unit/
│   │
│   ├── .env.example
│   └── requirements.txt
│
├── frontend/
│   ├── src/
│   │   ├── assets/
│   │   ├── components/
│   │   ├── context/
│   │   ├── hooks/
│   │   ├── layouts/
│   │   ├── pages/
│   │   ├── services/
│   │   ├── test/
│   │   ├── utils/
│   │   ├── App.jsx
│   │   └── main.jsx
│   │
│   ├── package.json
│   ├── package-lock.json
│   └── vite.config.js
│
├── screenshots/
├── reports/
├── prompts/
├── .gitignore
├── ASSESSMENT.md
└── README.md
```

---

## 🚀 Installation and Setup

### Prerequisites

Install the following software.

| Software | Recommended Version |
|---|---|
| Python | 3.12 |
| Node.js | 24 |
| npm | Included with Node.js |
| Git | Recent version |

- [Download Python](https://www.python.org/downloads/)
- [Download Node.js](https://nodejs.org/)
- [Download Git](https://git-scm.com/)

### 1. Clone the Repository

```bash
git clone --branch portfolio-update https://github.com/marellasiva/event-ticket-booking-system.git
```

```bash
cd event-ticket-booking-system
```

The following setup instructions use Windows Command Prompt.

### 2. Backend Setup

Navigate to the backend directory.

```cmd
cd backend
```

Create a Python virtual environment.

```cmd
py -3.12 -m venv .venv
```

Install the required dependencies.

```cmd
.venv\Scripts\python.exe -m pip install -r requirements.txt
```

### 3. Configure Environment Variables

Generate a random JWT secret for local development.

```cmd
.venv\Scripts\python.exe -c "import pathlib,secrets; p=pathlib.Path('.env'); p.exists() or p.write_text('JWT_SECRET_KEY='+secrets.token_hex(32))"
```

Refer to the [Environment Configuration Example](backend/.env.example) for additional settings.

| Variable | Purpose |
|---|---|
| APP_ENV | Application environment |
| DATABASE_URL | SQLite database connection |
| JWT_SECRET_KEY | JWT signing secret |
| JWT_ALGORITHM | Token signing algorithm |
| ACCESS_TOKEN_EXPIRE_MINUTES | Token expiration duration |
| CORS_ORIGINS | Allowed frontend origins |

Never commit private credentials or real environment files.

### 4. Initialize Sample Events

```cmd
.venv\Scripts\python.exe -m app.seed
```

This initializes the database and creates sample events for development.

### 5. Start the Backend Server

```cmd
.venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Backend API base URL:

```text
http://127.0.0.1:8000
```

Interactive Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

Keep the backend terminal running.

### 6. Frontend Setup

Open another Command Prompt window in the project root.

```cmd
cd frontend
```

Install dependencies.

```cmd
npm ci
```

Start the development server.

```cmd
npm run dev
```

Open the application in your browser.

```text
http://localhost:5173
```

---

## 👨‍💼 Administrator Account Setup

Public registration creates customer accounts.

To create the initial administrator, open a terminal in the backend directory and run:

```cmd
.venv\Scripts\python.exe -m app.admin_cli
```

Follow the interactive instructions and provide your administrator credentials.

The administrator account can then be used to manage events and ticket inventory.

---

## 📡 API Documentation

EventHub provides REST APIs through FastAPI.

### API Modules

| Module | Base Route | Purpose |
|---|---|---|
| Authentication | `/api/auth` | Registration and login |
| Events | `/api/events` | Event discovery and management |
| Bookings | `/api/bookings` | Ticket reservations and cancellation |

### Authentication Endpoints

| Method | Endpoint | Description |
|---|---|---|
| POST | `/api/auth/register` | Register a customer |
| POST | `/api/auth/login` | Authenticate a user |

### API Resources

- [Authentication Routes](backend/app/routers/auth.py)
- [Event Routes](backend/app/routers/events.py)
- [Booking Routes](backend/app/routers/bookings.py)
- [Database Models](backend/app/models/)
- [Validation Schemas](backend/app/schemas/)
- [Business Logic](backend/app/services/)

Swagger UI is available after starting the backend server.

[Open Local Swagger Documentation](http://127.0.0.1:8000/docs)

---

## 🧪 Testing and Quality Assurance

EventHub includes automated backend and frontend tests covering application functionality, business rules and important user interactions.

### Testing Summary

| Test Category | Result |
|---|---|
| Backend Tests | ✅ 163 Passed |
| Frontend Tests | ✅ 30 Passed |
| Frontend Test Files | ✅ 11 Passed |
| Total Automated Tests | ✅ 193 Passed |
| Frontend Production Build | ✅ Successful |
| Sample Data Initialization | ✅ Successful |

The results represent the verified project snapshot.

One non-failing Starlette TestClient deprecation warning was observed during backend testing.

### Backend Testing

Run the following command inside the backend directory.

```cmd
.venv\Scripts\python.exe -m pytest -q
```

### Backend Test Coverage

```cmd
.venv\Scripts\python.exe -m pytest --cov=app --cov-report=term-missing
```

### Frontend Testing

Run the following command inside the frontend directory.

```bash
npm test
```

### Production Build

```bash
npm run build
```

### Preview Production Build

```bash
npm run preview
```

The production frontend requires an accessible backend API.

---

## 🔍 Test Scenarios

| Test Scenario | Expected Behaviour |
|---|---|
| Valid user registration | Account created |
| Invalid login credentials | Authentication rejected |
| Duplicate registration | Duplicate account rejected |
| Search for an event | Matching events displayed |
| Filter by category | Relevant events displayed |
| Valid ticket reservation | Booking confirmed |
| Insufficient available seats | Booking rejected |
| Invalid ticket quantity | Validation error |
| Cancel eligible booking | Seats restored |
| Duplicate cancellation | Request rejected |
| Unauthorized event creation | Access denied |
| Access another user's booking | Access denied |
| Reserve tickets for a past event | Request rejected |

### Important Test Files

- [Authentication Tests](backend/tests/integration/test_auth_api.py)
- [Booking Tests](backend/tests/integration/test_booking_api.py)
- [Cancellation Tests](backend/tests/integration/test_booking_cancellation_api.py)
- [Booking History Tests](backend/tests/integration/test_booking_history_api.py)
- [Administrator Tests](backend/tests/integration/test_event_admin_api.py)
- [Event Search Tests](backend/tests/integration/test_event_search_api.py)
- [Frontend Tests](frontend/src/test/)

---

## 📋 Application Demonstration

Follow these steps to explore the application locally.

1. Register a new customer account.
2. Sign in using the registered credentials.
3. Browse upcoming events.
4. Apply search and category filters.
5. Select an event with available seats.
6. Reserve two tickets.
7. Verify the total booking amount.
8. Open **My Bookings**.
9. Confirm the reservation details.
10. Cancel the eligible booking.
11. Verify that the available seats are restored.

---

## 📚 Technical Concepts Demonstrated

- Full-stack application development
- RESTful API design
- Object-oriented programming
- Database relationships
- SQLAlchemy ORM
- Transaction management
- Inventory consistency
- Concurrent booking handling
- JWT authentication
- Role-based authorization
- Password hashing
- Request validation
- Exception handling
- React component architecture
- State management
- API integration
- Unit testing
- Integration testing
- Responsive web design
- Git version control

---

## 📌 Project Scope

EventHub demonstrates event management and ticket reservation workflows.

The current application supports authentication, event discovery, inventory management and booking cancellation.

The project uses SQLite for persistent storage and does not process real payments.

---

## 📚 Additional Documentation

| Documentation | Link |
|---|---|
| Original Assessment Documentation | [View Documentation](ASSESSMENT.md) |
| Test Reports | [View Test Report](reports/TEST_REPORT.md) |
| Application Screenshots | [View Screenshots](screenshots/) |
| Backend Source Code | [View Backend](backend/app/) |
| Frontend Source Code | [View Frontend](frontend/src/) |
| Database Models | [View Models](backend/app/models/) |

---

## 🔮 Future Enhancements

- [ ] PostgreSQL database integration
- [ ] QR code-based ticket generation
- [ ] Email booking confirmations
- [ ] Individual seat selection
- [ ] Advanced event analytics
- [ ] Password recovery functionality
- [ ] Database migrations using Alembic
- [ ] Docker containerization
- [ ] CI/CD using GitHub Actions
- [ ] Cloud deployment
- [ ] Automated end-to-end testing

---

## 🤖 AI-Assisted Development

This project was developed as part of the **Incubyte Software Craftsperson Apprenticeship assessment**.

GitHub Copilot and ChatGPT assisted with:

- Development planning
- Application implementation
- Debugging and troubleshooting
- Automated testing
- Code review
- Technical documentation

The original assessment documentation is preserved in [ASSESSMENT.md](ASSESSMENT.md).

---

## 👨‍💻 Developer

### Marella Siva

**MCA | Java Full Stack Developer | Aspiring Software Engineer**

Interested in backend engineering, full-stack development, database management, problem-solving and building practical software applications.

<p align="left">
  <a href="https://github.com/marellasiva">
    <img src="https://img.shields.io/badge/GitHub-181717?style=for-the-badge&logo=github&logoColor=white" alt="GitHub"/>
  </a>
  <a href="https://www.linkedin.com/in/marellasiva/">
    <img src="https://img.shields.io/badge/LinkedIn-0077B5?style=for-the-badge&logo=linkedin&logoColor=white" alt="LinkedIn"/>
  </a>
  <a href="https://marellasiva.github.io/">
    <img src="https://img.shields.io/badge/Portfolio-121011?style=for-the-badge&logo=googlechrome&logoColor=white" alt="Portfolio"/>
  </a>
</p>

---

<p align="center">
  <b>EventHub — Full-Stack Event Ticket Booking System</b>
</p>

<p align="center">
  Built with Python, FastAPI, React, SQLAlchemy and SQLite
</p>
