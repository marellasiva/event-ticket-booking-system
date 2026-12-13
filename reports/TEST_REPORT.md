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

## Commands executed

```text
backend/.venv/Scripts/python.exe -m pytest --cov=app --cov-report=term-missing --cov-report=xml:C:/.../reports/backend-coverage.xml --cov-report=html:C:/.../reports/backend-coverage-html --junitxml C:/.../reports/backend-test-report.xml
frontend/npm.cmd test -- --reporter=json --outputFile=../reports/frontend-test-report.json
frontend/npm.cmd run build
frontend/npm.cmd audit --omit=dev
backend/.venv/Scripts/python.exe -m pip check
```

## Backend results

- Total tests: 161
- Passed: 161
- Failed: 0
- Skipped: 0
- Actual statement coverage: 90%
- JUnit report: `reports/backend-test-report.xml`
- Coverage XML: `reports/backend-coverage.xml`
- Coverage HTML: `reports/backend-coverage-html/index.html`
- Backend warning: Starlette reports a TestClient/HTTPX deprecation warning. No backend test failed.

## Frontend results

- Total test suites: 21
- Test suites passed: 21
- Test suites failed: 0
- Total tests: 28
- Passed: 28
- Failed: 0
- Pending: 0
- JSON report: `reports/frontend-test-report.json`

## Integration testing

- CORS preflight test passed.
- OpenAPI inspection confirmed all 11 mandatory route definitions.
- Live browser/API verification confirmed registration, login, event creation/list/search/update, seat addition, booking, booking history, cancellation, and deletion in Phase 9/10 review workflows.
- Live seat verification confirmed booking two tickets reduced seats by two and cancellation restored exactly two seats.
- Repeated cancellation returned HTTP 409.
- Seed script integration tests passed and created 6 future events when repeated with no credentials.

## Production build

- Vite production build succeeded.
- Output: `frontend/dist/`
- Modules transformed: 2329
- Build warning: None in the final build.

## Browser and responsive testing

- Login and registration pages rendered successfully.
- User dashboard and seeded event cards rendered successfully.
- My Bookings showed confirmed/cancelled states and cancellation confirmation.
- Admin dashboard and event-management table rendered successfully.
- Horizontal viewport scrolling was verified for login and admin layouts after the responsive fix.
- The browser automation tool showed scaled inner viewport widths rather than exact requested viewport dimensions, so exact 375px/390px/768px/1024px/1440px screenshots were not claimed as exact automation results.
- Manual device-size confirmation is still recommended for submission screenshots.
- Browser console: no application JavaScript exception was reported during the reviewed workflows. Repeated duplicate-cancellation requests returned the expected HTTP 409 response.

## Bugs found and fixed

1. **Stored session was not revalidated after page refresh.**
   - Red test: stale stored user remained authenticated after the profile request returned 401.
   - Fix: AuthProvider now calls `/api/auth/me` for any restored session and clears token/user state if profile validation fails.
   - Commit: `faaed62 fix: validate stored session after page refresh`.

2. **Admin table/mobile layout could produce document-level horizontal overflow.**
   - Red test: CSS contained no document and table overflow safeguards.
   - Fix: added `overflow-x: hidden` to HTML/body, contained the admin main area, and kept the event table scrollable inside `.table-scroll`.
   - Commit: `b583431 fix: contain responsive admin table overflow`.

## Remaining issues

- The Starlette TestClient/HTTPX deprecation warning remains, but no tests fail.
- Session storage is used for the JWT because the current frontend architecture is browser-session based. HttpOnly cookie auth would be a future hardening option.
- Exact mobile/tablet screen-size automation was limited by the browser automation viewport behavior.
- Actual assessment screenshots and complete AI conversation exports are intentionally not claimed in this report.

## Not executed

- No external real payment workflow exists or is required.
- No separate browser screenshot matrix was committed as assessment evidence.
- No deployment was performed.
