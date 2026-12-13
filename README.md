# Showtime: Event Ticket Booking System

A full-stack event ticket booking app, built for the Incubyte TDD kata. Users sign up, browse and search upcoming events, book tickets and cancel their bookings. Admins create, edit and delete events and add seats.

- **Backend:** Python, FastAPI, SQLAlchemy 2, SQLite (file-backed), JWT auth, bcrypt, pytest
- **Frontend:** React 19, Vite, Tailwind CSS v4, React Router, Vitest and Testing Library
- **Tests:** 53 backend tests (98% coverage) and 14 frontend tests. See [`docs/test-report.md`](docs/test-report.md).
- **Live demo:** https://event-ticket-booking-three-orpin.vercel.app
  (log in as `user@tickets.dev` / `user1234`, or as admin with `admin@tickets.dev` / `admin123`; the free backend may take up to a minute to wake up, and demo data resets when it restarts)

![Events dashboard](docs/screenshots/02-events-dashboard.png)

---

## Features

| Area | What it does |
|---|---|
| Auth | Register and log in. Log-in returns a JWT that the SPA sends as `Authorization: Bearer <token>`. If a token is expired or invalid, the user is logged out. |
| Events | Logged-in users see upcoming events, soonest first, and can search by name, venue, category, date range and price range (filters combine). |
| Admin | Create, edit and delete events, and add seats. Event codes are unique and case-insensitive. A duplicate code is rejected with a clear error. |
| Booking | Choose a ticket count and see the total. The Book button is disabled when an event is sold out or has started. |
| My Bookings | A user's own bookings, newest first, with their status. Cancel appears only on bookings that can still be cancelled. |

### Business rules and where they are enforced

All rules are enforced in the backend service layer and covered by tests. The UI mirrors them so users get feedback straight away, but the backend never relies on the UI.

| Rule | Implementation | Tests |
|---|---|---|
| Unique event code (create and update) | `event_service._ensure_code_free` → 409 | `test_duplicate_event_code_is_rejected`, `test_update_to_existing_code_is_rejected`, `test_event_code_uniqueness_ignores_case` |
| Ticket count is a whole number ≥ 1 and ≤ seats available; seats unchanged on rejection | `BookingCreate` schema (422) and `booking_service.book_tickets` (400) | `test_invalid_ticket_count_is_rejected_and_seats_unchanged`, `test_cannot_book_more_tickets_than_available` |
| No booking for an event that has started | `book_tickets` | `test_cannot_book_an_event_that_has_started` |
| Booking stores user, event, tickets, total price (frozen), booked-at time and status | `Booking` model | `test_successful_booking_is_recorded_and_reduces_seats`, `test_total_price_uses_price_at_time_of_booking` |
| Only the owner can cancel, only before the event starts, never twice; tickets go back to the event | `booking_service.cancel_booking` | `test_only_the_owner_can_cancel`, `test_cannot_cancel_after_event_has_started`, `test_booking_cannot_be_cancelled_twice`, `test_cancel_marks_booking_cancelled_and_returns_seats` |
| No overselling when two bookings arrive at once | Seats decrease in one conditional `UPDATE … WHERE seats_available >= n` | `test_can_book_exactly_the_remaining_seats` |

---

## API

All endpoints except auth need a bearer token. Endpoints marked **admin** return 403 for non-admin users.

| Method | Path | Notes |
|---|---|---|
| POST | `/api/auth/register` | `{name, email, password}` → 201. Duplicate e-mail → 409 |
| POST | `/api/auth/login` | `{email, password}` → `{access_token, token_type, user}` |
| GET | `/api/events` | Upcoming events, soonest first |
| GET | `/api/events/search` | Query params: `name`, `venue`, `category`, `date_from`, `date_to`, `min_price`, `max_price` |
| POST | `/api/events` | **admin**: create |
| PUT | `/api/events/:id` | **admin**: partial update |
| DELETE | `/api/events/:id` | **admin**: also removes the event's bookings |
| POST | `/api/events/:id/add-seats` | **admin**: `{ "seats": 50 }` |
| POST | `/api/events/:id/book` | `{ "tickets": 2 }` → 201 with the booking |
| GET | `/api/bookings/me` | The logged-in user's bookings |
| POST | `/api/bookings/:id/cancel` | Owner only, before the event starts |

When the backend is running, interactive docs are at <http://localhost:8000/docs>.

**Event fields:** `id`, `code`, `name`, `venue`, `category` (`concert`, `conference`, `sports`, `theatre`, `comedy` or `other`), `starts_at`, `price`, `seats_available`.

**Admins:** any e-mail listed in the `ADMIN_EMAILS` environment variable gets the admin role on registration. The default is `admin@tickets.dev`.

---

## Running locally

You need Python 3.11+ and Node.js 20+.

### 1. Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python seed.py                     # optional: demo users and events
uvicorn app.main:app --reload --port 8000
```

The API runs on http://localhost:8000 and stores data in `backend/tickets.db`. Optional environment variables: `DATABASE_URL`, `JWT_SECRET`, `ADMIN_EMAILS`, `CORS_ORIGINS`, `ACCESS_TOKEN_EXPIRE_MINUTES`.

### 2. Frontend

Open a second terminal:

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173. The Vite dev server forwards `/api` requests to the backend on port 8000.

**Demo accounts** (after `python seed.py`):

| Role | E-mail | Password |
|---|---|---|
| Admin | `admin@tickets.dev` | `admin123` |
| User | `user@tickets.dev` | `user1234` |

### 3. Tests

```bash
cd backend && python -m pytest --cov=app --cov-report=term-missing
cd frontend && npm test
```

Each backend test gets its own SQLite database file, so tests never share state.

---

## Deployment

- **Backend:** Render free web service. Root directory `backend`, start command `python seed.py && uvicorn app.main:app --host 0.0.0.0 --port $PORT`, with `JWT_SECRET` and `PYTHON_VERSION` set as environment variables.
- **Frontend:** Vercel. Root directory `frontend`, Vite preset. `frontend/vercel.json` forwards `/api/*` to the Render backend and sends every other route to `index.html` so the SPA's routes work on refresh.

---

## Project structure

```
backend/
  app/
    main.py              app factory, routers, domain-error → HTTP mapping
    config.py            settings from environment variables
    database.py          engine, session, get_db dependency
    models.py            User, Event, Booking
    schemas.py           Pydantic request/response models and validation
    security.py          bcrypt hashing, JWT create/decode
    deps.py              get_current_user, require_admin
    routers/             auth.py, events.py, bookings.py  (HTTP layer only)
    services/            event_service.py, booking_service.py, errors.py  (business rules)
  tests/                 test_auth.py, test_events.py, test_bookings.py, conftest.py, factories.py
  seed.py
frontend/
  src/
    lib/                 api.js (fetch + JWT), rules.js (UI rules and formatting), with tests
    context/             AuthContext, ToastContext
    components/          EventCard, BookModal, EventForm, Navbar, ui.jsx
    pages/               AuthPage, EventsPage, BookingsPage, AdminPage
  vercel.json            production rewrites (API proxy + SPA fallback)
docs/                    screenshots and test report
prompts/                 AI chat history (see "My AI Usage")
```

**Design notes**

- **Thin routers, testable services:** routers only handle HTTP, and the business rules live in `services/`. Services raise domain errors (`NotFound`, `Conflict`, `Forbidden`, `DomainError`), which one exception handler turns into HTTP responses. This keeps the rules separate from FastAPI (single responsibility).
- **Times are stored as naive UTC.** The API accepts timezone-aware ISO strings and converts them to UTC. The frontend reads API times as UTC and shows them in the user's local time.
- **Prices are frozen when a booking is made,** so a later price change doesn't affect existing bookings.

---

## Screenshots

| | |
|---|---|
| Register ![](docs/screenshots/01-register.png) | Search and filters ![](docs/screenshots/03-search-filters.png) |
| Booking modal ![](docs/screenshots/04-book-modal.png) | After booking (seats updated) ![](docs/screenshots/05-after-booking.png) |
| My Bookings with a cancelled booking ![](docs/screenshots/06-my-bookings.png) | Admin: manage events ![](docs/screenshots/07-admin.png) |
| Admin: duplicate code rejected ![](docs/screenshots/08-admin-duplicate-code-error.png) | Admin: add seats to a sold-out event ![](docs/screenshots/09-admin-add-seats.png) |
| Mobile ![](docs/screenshots/10-mobile.png) | |

---

## Test report

The full output is in [`docs/test-report.md`](docs/test-report.md). Summary:

- **Backend:** 53 passed, 98% statement coverage of `app/`
- **Frontend:** 14 passed (UI rules, API error handling, EventCard button states)

The commit history follows Red → Green → Refactor: each feature starts with a `test: … (red)` commit of failing tests, followed by a `feat: … (green)` commit that makes them pass, and `refactor:` commits where needed.

---

## My AI Usage

### Tools used
- **Claude (claude.ai, Claude Opus 5.5)**: my main AI pair programmer for this kata.

### How I used it
- **Planning:** I shared the kata PDF with Claude and chose the stack with it. I picked FastAPI + SQLite + React/Tailwind because FastAPI is the stack I know best and SQLite meets the "real database, not in-memory" rule with no setup.
- **Test-first workflow:** for each feature (auth → events → bookings), Claude first wrote the failing tests from the kata's business rules, and these were committed as the red step. Claude then wrote the implementation, the tests went green, and that was committed separately. Refactors, such as faster bcrypt in tests and cleaner validators, were their own commits.
- **Code generation:** Claude generated most of the backend code (models, schemas, services, routers), the React pages and components, the demo seed script, and this README.
- **Deployment:** Claude walked me through deploying the backend to Render and the frontend to Vercel, with a `vercel.json` rewrite that forwards `/api` requests to the backend.
- **Verification:** the full test suites were run after every step. The running app was checked end to end in a headless browser (register/login, search, booking, cancelling, admin create with a duplicate code, add seats), and those runs produced the screenshots above.
- **Transparency:** every commit where AI was used has a `Co-authored-by: Claude <claude@users.noreply.github.com>` trailer. The full chat history is in [`prompts/`](prompts/).

### Reflection
Working with Claude changed how I approached this TDD kata. Instead of starting with code, I started with the business rules, turning each one into a failing test before anything was implemented. That made the AI's output easier to trust: generated code had to pass tests written from the spec, not the other way round. AI saved me the most time on boilerplate like models, schemas and UI components, which let me focus on decisions such as where rules are enforced, how to store times in UTC, and how to prevent overselling seats. The trade-off was responsibility: I had to read every file and question the design so that I understand and own it. Next time, I'd write more of the tests myself before involving AI.
