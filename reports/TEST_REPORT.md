# EventHub — Test Report

**Project:** EventHub – Event Ticket Booking System  
**Execution date:** 2026-12-13  
**Environment:** Windows, VS Code, Python 3.12.10, Node.js v26.15.0, npm 11.21.3, SQLite

## Tools

- Backend: Pytest 8.4.2, pytest-cov 7.1.0, HTTPX, FastAPI/TestClient
- Frontend: Vitest 5.1.2, React Testing Library, jsdom 31.2.0
- Coverage: coverage.py 7.18.0
- Build: Vite 6.4.6
- Browser: VS Code integrated Playwright/browser automation

## Commands Executed

Backend testing, executed from the backend directory:

```powershell
.\.venv\Scripts\python.exe -m pytest -v --cov=app --cov-report=term-missing --cov-report=xml:../reports/backend-coverage.xml --cov-report=html:../reports/backend-coverage-html --junitxml=../reports/backend-test-report.xml
```

Frontend testing, executed from the frontend directory:

```powershell
npm.cmd exec -- vitest run --reporter=default --reporter=json --outputFile=../reports/frontend-test-report.json
```

Production build:

```powershell
npm.cmd run build
```

Git whitespace verification, executed from the project root:

```powershell
git diff --check
```

## Overall Test Summary

| Metric | Result |
|---|---:|
| Backend tests passed | 163 |
| Frontend tests passed | 30 |
| Total automated tests | 193 |
| Total passed | 193 |
| Total failed | 0 |
| Test pass rate | 100% |
| Backend statement coverage | 90.45% |
| Production build | Successful |
| Git whitespace check | Passed |

## Backend Results

- Total tests: 163
- Passed: 163
- Failed: 0
- Skipped: 0
- Actual statement coverage: 90.45%
- Execution duration: 22.81 seconds
- JUnit report: `reports/backend-test-report.xml`
- Coverage XML: `reports/backend-coverage.xml`
- Coverage HTML: `reports/backend-coverage-html/index.html`
- Backend warning: One Starlette TestClient/HTTPX deprecation warning remains.

## Frontend Results

- Total test files: 11
- Test files passed: 11
- Test files failed: 0
- Total tests: 30
- Passed: 30
- Failed: 0
- Execution duration: 6.91 seconds
- JSON report: `reports/frontend-test-report.json`

### Frontend Test Breakdown

| Test file | Tests passed |
|---|---:|
| EventCard.test.jsx | 4 |
| SearchFilters.test.jsx | 3 |
| AdminEventForm.test.jsx | 4 |
| BookingHistoryList.test.jsx | 3 |
| AuthForm.test.jsx | 2 |
| BookingModal.test.jsx | 4 |
| ProtectedRoute.test.jsx | 4 |
| encoding-safety.test.js | 1 |
| AuthContext.test.jsx | 1 |
| responsive-layout.test.js | 1 |
| apiClient.test.js | 3 |
| **Total** | **30** |

## Integration Testing

The backend automated tests cover:

- User registration and authentication
- Administrator authorization
- Event creation, listing, searching, updating and deletion
- Event seat addition
- Ticket booking and quantity validation
- Booking history
- Booking cancellation and seat restoration
- Duplicate cancellation prevention
- Booking concurrency
- Database persistence
- Seed data validation
- CORS configuration

Earlier Phase 9/10 review records report successful browser/API verification of the mandatory workflows and all 11 required API route definitions.

The latest manual browser checks confirmed ticket booking, booking history and administrator login.

A complete manual retest following the latest changes is still recommended.

## Production Build

- Build tool: Vite 6.4.6
- Build status: Successful
- Output directory: `frontend/dist/`
- Modules transformed: 2329
- Build duration: 4.48 seconds
- Build errors: None reported

| Build artifact | Size | Gzip size |
|---|---:|---:|
| index.html | 0.60 kB | 0.36 kB |
| CSS bundle | 38.78 kB | 9.54 kB |
| JavaScript bundle | 383.67 kB | 121.95 kB |

## Browser and Responsive Testing

Earlier browser review records include:

- Login and registration page rendering
- User dashboard and seeded event cards
- Confirmed and cancelled booking states
- Cancellation confirmation dialog
- Admin dashboard and event-management table
- Responsive layout and horizontal overflow checks

The browser automation tool reported scaled inner viewport widths rather than exact requested viewport dimensions. Exact device-size verification is therefore not claimed.

Assessment screenshots are stored in the `screenshots/` directory. Their final accuracy and privacy review remain necessary.

## Bugs Found and Fixed

### 1. Stored Session Validation

- Issue: A stale stored user could remain authenticated after the profile request returned HTTP 401.
- Fix: AuthProvider validates restored sessions and clears invalid authentication state.
- Existing commit: `faaed62 fix: validate stored session after page refresh`.

### 2. Responsive Admin Table Overflow

- Issue: The administrator table could produce document-level horizontal overflow.
- Fix: Added layout containment and table-level horizontal scrolling.
- Existing commit: `b583431 fix: contain responsive admin table overflow`.

### 3. Invalid Seed Administrator Email

- Issue: The seed integration test failed because an invalid administrator email was not rejected.
- Fix: Added administrator input validation using the existing registration validation schema.
- Verification: All 163 backend tests passed after the correction.

### 4. Frontend Text Encoding

- Issue: Corrupted characters appeared in loading messages and booking notifications.
- Affected files:
  - `DashboardPage.jsx`
  - `BookingsPage.jsx`
  - `AdminEventsPage.jsx`
- Fix: Replaced corrupted character sequences with readable text.
- Verification: The encoding-safety test passed.

### 5. Missing Event Search Categories

- Issue: Cricket, Technology, Cultural and Workshop were missing from the category dropdown.
- Fix: Restored the original categories and the corresponding automated test.
- Verification: All three SearchFilters tests passed in the final frontend test run.

## Remaining Issues and Limitations

- One Starlette TestClient/HTTPX deprecation warning remains.
- JWT authentication uses browser session storage. HttpOnly cookie authentication could provide additional security hardening in a future version.
- Exact physical mobile and tablet device testing has not been independently confirmed.
- Additional regression checks for preserving seat inventory and deleted-event status during reseeding are recommended.
- Final manual verification of administrator search and event-management workflows remains necessary.
- AI conversation archive completeness and privacy checks remain pending.

## Not Executed

- External payment processing is not implemented or required by the assessment.
- No production deployment was performed.
- A complete physical-device testing matrix was not executed.

## Conclusion

The latest automated test execution completed successfully with 193 passing tests and zero failures. Backend statement coverage reached 90.45%, and the frontend production build completed successfully.

The automated results demonstrate successful execution of the implemented test suite. Final manual functionality checks, documentation review and submission privacy checks remain necessary before submission.