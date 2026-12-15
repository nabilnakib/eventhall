# EventHall

A runnable foundation for the EventHall venue-booking ecosystem, based on the supplied 23-page development blueprint. This repository was created because no existing source repository was attached; no existing code was available to preserve.

## Current implementation status

This is an initial implementation increment, not a claim that the full ecosystem is complete. It delivers a working FastAPI inquiry/venue API, PostgreSQL schema and migration including database-level allocation overlap protection, a Next.js public discovery/inquiry frontend, a Flutter project starter, Docker Compose, and automated API tests. Authentication/payment/email/push integrations remain deliberately unconfigured until real provider credentials and policies are supplied.

See [docs/TRACEABILITY.md](docs/TRACEABILITY.md) and [docs/NEXT_STEPS.md](docs/NEXT_STEPS.md).

## Run locally

```bash
cp .env.example .env
docker compose up --build
```

- API: http://localhost:8000
- OpenAPI: http://localhost:8000/docs
- Website: http://localhost:3000

The API starts with PostgreSQL. The initial migration creates the schema. Sample venue/space records are clearly marked as replaceable sample content.

## Run API tests locally

```bash
cd apps/api
python -m venv .venv && . .venv/bin/activate
pip install -e '.[dev]'
pytest
```

SQLite is used for fast API unit tests; PostgreSQL-only exclusion-constraint/concurrency tests are documented separately and must run against PostgreSQL before production release.

## Booking engine milestone (v0.2)

The API now includes an initial availability check and 15-minute temporary resource holds:

- `GET /api/v1/availability?space_id=1&start_at=...&end_at=...&guest_count=...`
- `POST /api/v1/reservations/holds`
- `GET /api/v1/reservations/{reference}`

All date-time inputs must include a UTC offset. Availability is advisory and never reserves a date. A hold is temporary and is not a confirmed reservation. Confirmation, quote acceptance, payment processing, authenticated ownership, staff approval, and background hold cleanup are not implemented yet.

For PostgreSQL, run Alembic migrations through `0002_booking_engine`. The migration adds a database exclusion constraint over active half-open time ranges, so adjacent bookings are allowed while overlapping active allocations are rejected. SQLite is supported for local tests but does not provide the same concurrency guarantee.

Run backend tests from `apps/api` with `pip install -e '.[dev]'` followed by `pytest -q`.
