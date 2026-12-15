# Booking engine milestone — delivery notes

Date: 2026-12-14

## Delivered
- Added `resources`, `reservations`, and timestamp-based `allocations` ORM models.
- Added `GET /api/v1/availability` for an advisory availability check.
- Added `POST /api/v1/reservations/holds` for a 15-minute temporary hold.
- Added `GET /api/v1/reservations/{reference}` for hold/reference lookup.
- Added space capacity and active-resource validation.
- Added expired-hold reconciliation on availability and hold requests.
- Added Alembic migration `0002_booking_engine`; PostgreSQL uses an exclusion constraint over `tsrange(start_at, end_at, '[)')` for active allocations.
- Added automated tests for overlapping holds, adjacent slots, and capacity limits.

## Verification
- `python -m pytest -q`: 6 passed.
- `python -m compileall -q app alembic/versions tests`: passed.

## Not yet delivered
This is the first backend milestone, not the completed booking system. No login or ownership checks exist yet; do not expose the hold endpoints publicly. Holds are reconciled when availability/hold endpoints are called, not by a durable scheduled worker. There is no quote, acceptance, approval, confirmation, payment, refund, outbox, or cancellation implementation yet. SQLite tests do not prove PostgreSQL concurrency behavior; apply migration 0002 and run dedicated PostgreSQL integration/concurrency tests before production.
