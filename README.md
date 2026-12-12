# 🎟️ TicketHub – Event Ticket Booking System

Full-stack event ticket booking app.
**Backend:** Python, FastAPI, SQLAlchemy, SQLite, JWT auth. **Frontend:** React (Vite), Tailwind CSS, HTML5/CSS3. **Tests:** pytest (37 tests, 97% coverage).

## Features
- Register / login with JWT; protected endpoints; admin vs user roles
- Admin: add, update, delete events and add seats
- Users: browse upcoming events, search (name, venue, category, date range, price range), book N tickets, view and cancel bookings
- Business rules: unique event code, ticket count validation (whole number ≥ 1 and ≤ seats), no booking past events, price snapshot at booking time, cancel only own booking, only before start, never twice, seats returned on cancel
- Seats are decremented with an atomic conditional `UPDATE`, so concurrent bookings cannot oversell

## Run locally
### Backend (Python 3.10+)
```bash
cd backend
python -m venv .venv && source .venv/bin/activate    # Windows: .venv\Scripts\activate
pip install -r requirements.txt
export ADMIN_EMAILS=admin@example.com                 # emails that register as admin (default: admin@example.com)
uvicorn app.main:app --reload                         # http://localhost:8000/docs
```
### Frontend (Node 18+)
```bash
cd frontend
npm install
npm run dev                                           # http://localhost:5173
```
Register with `admin@example.com` to get an admin account; any other email is a normal user.

### Tests
```bash
cd backend
pytest --cov=app --cov-report=term-missing
```
Full results: see [TEST_REPORT.txt](TEST_REPORT.txt). Summary: **37 passed, 97% coverage**.

## API summary
| Method | Path | Access |
|---|---|---|
| POST | /api/auth/register, /api/auth/login | public |
| GET | /api/events, /api/events/search | logged in |
| POST/PUT/DELETE | /api/events, /api/events/:id | admin |
| POST | /api/events/:id/add-seats | admin |
| POST | /api/events/:id/book | logged in |
| GET | /api/bookings/me | logged in |
| POST | /api/bookings/:id/cancel | owner |

## Design notes
Routers (HTTP) → services (business rules) → models (SQLAlchemy). Domain errors are `ServiceError`s turned into clear JSON messages by one handler.

## Screenshots
| Login | Events |
|---|---|
| ![Login](screenshots/login.png) | ![Events](screenshots/events.png) |

| Booking | My Bookings |
|---|---|
| ![Booking](screenshots/booking.png) | ![My Bookings](screenshots/my-bookings.png) |

**Admin form**

![Admin form](screenshots/admin-form.png)

## My AI Usage
**Tool used:** Claude (Anthropic), through claude.ai.

**How I used it:** I gave Claude the assessment brief, and it generated the first version of the FastAPI backend, the pytest suite and the React/Tailwind frontend. After that I worked with it step by step. I set up Python and Node on my MacBook, ran both servers, and tested every flow by hand in the browser: registering, admin event creation, booking, cancelling and search. When something broke I debugged it with Claude. For example, the frontend could not reach the backend when the backend process had stopped, and the admin form lost input focus after every keystroke because a component was defined inside another component. I ran the test suite myself (37 tests, 97% coverage) and made the Git commits, with Claude as co-author on each one. The tests were committed before the implementation, but both were generated together, so this is not a literal red-green-refactor history.

**Reflection:** 
I used Claude AI and it really helped me to understand the problem statement faster and in an easier way. then i asked Claude to generate the code. but while running the code, i encountered into few issues. I had to check those issues myself, if i couldn't understand them, i asked Claude to explain the bug and how to fix it. Claude AI helped me to understand each and every step in the code and made it very faster to complete the assignment.
