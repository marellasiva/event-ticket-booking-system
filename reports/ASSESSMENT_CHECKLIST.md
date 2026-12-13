# EventHub — Mandatory Assessment Checklist

| Area | Mandatory requirement | Status | Evidence |
| --- | --- | --- | --- |
| Backend | FastAPI REST API | Implemented | 11 route paths registered in OpenAPI tests |
| Database | Persistent SQLite through SQLAlchemy | Implemented | Database configuration and 161 passing tests |
| Auth | Registration/login JWT | Implemented | Auth integration tests |
| Auth | USER/ADMIN authorization | Implemented | Role and protected-route tests |
| User | Unique email/password hash/role | Implemented | User model and auth tests |
| Event | Unique ID/code and CRUD fields | Implemented | Event model/admin tests |
| Event | Duplicate code validation | Implemented | Create/update duplicate tests |
| Search | Name/venue/category/date/price | Implemented | Search integration suite |
| Booking | Positive whole tickets and seat safety | Implemented | Booking quantity/concurrency tests |
| Booking | Total price snapshot and confirmed status | Implemented | Booking model/API tests |
| Booking | Past/deleted/sold-out rejection | Implemented | Booking rule tests |
| Cancellation | Owner, timing, status, seat restoration | Implemented | Cancellation suite |
| Concurrency | Prevent overselling and duplicate restoration | Implemented | Threaded booking/cancellation tests |
| Frontend | React/Vite/Tailwind | Implemented | 28 frontend tests, production build |
| Frontend | Login and registration | Implemented | Auth forms and tests |
| Frontend | Dashboard/search/booking/history | Implemented | Live API/browser verification |
| Frontend | Protected/admin routes | Implemented | Route and role tests |
| Frontend | Responsive layout | Implemented with note | Browser checks plus responsive overflow regression test |
| API integration | All 11 frontend-to-backend endpoints | Implemented | Axios service modules and live API checks |
| CORS | Configured frontend origins | Implemented | CORS test and live Vite proxy |
| Seed | Optional secure repeatable development seed | Implemented | Seed service and tests |
| TDD | Red-Green commits | Implemented | Test-first commits and bug-fix commits in Git history |
| Git | Co-author trailers | Implemented | AI co-author trailers in committed work |
| Tests | Actual reports | Implemented | JUnit, XML, HTML, JSON and markdown reports |

## 11 mandatory APIs

1. POST `/api/auth/register` — implemented/tested.
2. POST `/api/auth/login` — implemented/tested.
3. POST `/api/events` — implemented/tested.
4. GET `/api/events` — implemented/tested.
5. GET `/api/events/search` — implemented/tested.
6. PUT `/api/events/{event_id}` — implemented/tested.
7. DELETE `/api/events/{event_id}` — implemented/tested.
8. POST `/api/events/{event_id}/book` — implemented/tested.
9. POST `/api/events/{event_id}/add-seats` — implemented/tested.
10. GET `/api/bookings/me` — implemented/tested.
11. POST `/api/bookings/{booking_id}/cancel` — implemented/tested.

## Phase 10 remaining review items

- Exact physical screen-size screenshots should be captured as manual final submission evidence.
- Full AI conversation exports and personal reflection remain for Phase 11.
- Deployment remains optional.
