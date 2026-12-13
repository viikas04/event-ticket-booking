# Test report

Generated 2026-12-13 12:22 UTC from a clean checkout.

## Backend — pytest with coverage

```
$ cd backend && python -m pytest -vv --cov=app --cov-report=term-missing
============================= test session starts ==============================
platform linux -- Python 3.13.18, pytest-9.1.1, pluggy-1.6.0 -- /usr/local/bin/python
rootdir: backend
configfile: pytest.ini
testpaths: tests
plugins: anyio-4.15.1, platformdirs-4.13.5, cov-7.1.0
collecting ... collected 53 items

tests/test_auth.py::test_register_creates_user_and_hides_password PASSED [  1%]
tests/test_auth.py::test_register_rejects_duplicate_email PASSED         [  3%]
tests/test_auth.py::test_register_rejects_short_password PASSED          [  5%]
tests/test_auth.py::test_admin_email_gets_admin_role PASSED              [  7%]
tests/test_auth.py::test_login_returns_jwt_for_valid_credentials PASSED  [  9%]
tests/test_auth.py::test_login_rejects_wrong_password PASSED             [ 11%]
tests/test_auth.py::test_login_rejects_unknown_email PASSED              [ 13%]
tests/test_bookings.py::test_booking_requires_a_token PASSED             [ 15%]
tests/test_bookings.py::test_successful_booking_is_recorded_and_reduces_seats PASSED [ 16%]
tests/test_bookings.py::test_total_price_uses_price_at_time_of_booking PASSED [ 18%]
tests/test_bookings.py::test_invalid_ticket_count_is_rejected_and_seats_unchanged[0] PASSED [ 20%]
tests/test_bookings.py::test_invalid_ticket_count_is_rejected_and_seats_unchanged[-1] PASSED [ 22%]
tests/test_bookings.py::test_invalid_ticket_count_is_rejected_and_seats_unchanged[2.5] PASSED [ 24%]
tests/test_bookings.py::test_invalid_ticket_count_is_rejected_and_seats_unchanged[two] PASSED [ 26%]
tests/test_bookings.py::test_invalid_ticket_count_is_rejected_and_seats_unchanged[None] PASSED [ 28%]
tests/test_bookings.py::test_cannot_book_more_tickets_than_available PASSED [ 30%]
tests/test_bookings.py::test_can_book_exactly_the_remaining_seats PASSED [ 32%]
tests/test_bookings.py::test_cannot_book_an_event_that_has_started PASSED [ 33%]
tests/test_bookings.py::test_booking_unknown_event_returns_404 PASSED    [ 35%]
tests/test_bookings.py::test_my_bookings_lists_only_my_bookings_newest_first PASSED [ 37%]
tests/test_bookings.py::test_my_bookings_requires_a_token PASSED         [ 39%]
tests/test_bookings.py::test_cancel_marks_booking_cancelled_and_returns_seats PASSED [ 41%]
tests/test_bookings.py::test_booking_cannot_be_cancelled_twice PASSED    [ 43%]
tests/test_bookings.py::test_only_the_owner_can_cancel PASSED            [ 45%]
tests/test_bookings.py::test_cannot_cancel_after_event_has_started PASSED [ 47%]
tests/test_bookings.py::test_cancel_unknown_booking_returns_404 PASSED   [ 49%]
tests/test_bookings.py::test_deleting_an_event_removes_its_bookings PASSED [ 50%]
tests/test_events.py::test_events_endpoints_require_a_token PASSED       [ 52%]
tests/test_events.py::test_invalid_token_is_rejected PASSED              [ 54%]
tests/test_events.py::test_non_admin_cannot_create_event PASSED          [ 56%]
tests/test_events.py::test_admin_creates_event PASSED                    [ 58%]
tests/test_events.py::test_duplicate_event_code_is_rejected PASSED       [ 60%]
tests/test_events.py::test_event_code_uniqueness_ignores_case PASSED     [ 62%]
tests/test_events.py::test_create_rejects_invalid_fields PASSED          [ 64%]
tests/test_events.py::test_list_returns_only_upcoming_events_sorted_by_date PASSED [ 66%]
tests/test_events.py::test_search_by_name_is_case_insensitive_partial PASSED [ 67%]
tests/test_events.py::test_search_by_venue PASSED                        [ 69%]
tests/test_events.py::test_search_by_category PASSED                     [ 71%]
tests/test_events.py::test_search_by_price_range PASSED                  [ 73%]
tests/test_events.py::test_search_by_date_range PASSED                   [ 75%]
tests/test_events.py::test_search_combines_filters PASSED                [ 77%]
tests/test_events.py::test_admin_updates_event PASSED                    [ 79%]
tests/test_events.py::test_update_to_existing_code_is_rejected PASSED    [ 81%]
tests/test_events.py::test_update_keeping_own_code_is_allowed PASSED     [ 83%]
tests/test_events.py::test_update_unknown_event_returns_404 PASSED       [ 84%]
tests/test_events.py::test_non_admin_cannot_update_or_delete PASSED      [ 86%]
tests/test_events.py::test_admin_deletes_event PASSED                    [ 88%]
tests/test_events.py::test_admin_adds_seats PASSED                       [ 90%]
tests/test_events.py::test_add_seats_must_be_positive_whole_number PASSED [ 92%]
tests/test_events.py::test_non_admin_cannot_add_seats PASSED             [ 94%]
tests/test_events.py::test_timezone_aware_start_time_is_stored_in_utc PASSED [ 96%]
tests/test_events.py::test_expired_token_is_rejected PASSED              [ 98%]
tests/test_health.py::test_health_endpoint_returns_ok PASSED             [100%]

================================ tests coverage ================================
_______________ coverage: platform linux, python 3.13.18-final-0 _______________

Name                              Stmts   Miss  Cover   Missing
---------------------------------------------------------------
app/__init__.py                       0      0   100%
app/config.py                         8      0   100%
app/database.py                      15      4    73%   23-27
app/deps.py                          18      0   100%
app/main.py                          26      0   100%
app/models.py                        34      0   100%
app/routers/__init__.py               0      0   100%
app/routers/auth.py                  24      0   100%
app/routers/bookings.py              17      0   100%
app/routers/events.py                27      0   100%
app/schemas.py                       82      0   100%
app/security.py                      17      0   100%
app/services/__init__.py              0      0   100%
app/services/booking_service.py      39      2    95%   27-28
app/services/errors.py               11      0   100%
app/services/event_service.py        57      0   100%
---------------------------------------------------------------
TOTAL                               375      6    98%
============================== 53 passed in 4.44s ==============================
```

## Frontend — Vitest

```
$ cd frontend && npm test

 RUN  v5.1.2 frontend

 ✓ src/components/EventCard.test.jsx > EventCard > enables Book for an upcoming event with seats 67ms
 ✓ src/components/EventCard.test.jsx > EventCard > disables Book when sold out 5ms
 ✓ src/components/EventCard.test.jsx > EventCard > disables Book once the event has started 4ms
 ✓ src/lib/rules.test.js > parseApiDate > treats API timestamps (naive UTC) as UTC 1ms
 ✓ src/lib/rules.test.js > bookingState > is bookable when the event is upcoming and has seats 1ms
 ✓ src/lib/rules.test.js > bookingState > is sold out when no seats are left 0ms
 ✓ src/lib/rules.test.js > bookingState > is closed once the event has started 0ms
 ✓ src/lib/rules.test.js > canCancel > allows cancelling a confirmed booking before the event 0ms
 ✓ src/lib/rules.test.js > canCancel > does not allow cancelling twice 0ms
 ✓ src/lib/rules.test.js > canCancel > does not allow cancelling after the event started 0ms
 ✓ src/lib/rules.test.js > formatPrice > formats rupees in Indian style 0ms
 ✓ src/lib/api.test.js > errorMessage > uses a string detail as is 1ms
 ✓ src/lib/api.test.js > errorMessage > joins FastAPI validation errors 0ms
 ✓ src/lib/api.test.js > errorMessage > falls back when there is no detail 0ms

 Test Files  3 passed (3)
      Tests  14 passed (14)
   Start at  17:52:21
   Duration  1.80s (environment 74%, setup 12%, tests 6%, import 6%, transform 2%, worker 1%)

    Isolate  3 workers spawned · ~458ms startup each (spawn + environment, per file)
             at least ~916ms faster with isolate: false — reuses workers across files instead of one per file

```
