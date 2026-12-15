# Fixes, 14 December 2026

- PostgreSQL migration 0002 used tsrange on timezone-aware columns; now tstzrange.
- Holds and reservation lookup require STAFF_API_KEY (temporary, until sign-in exists).
- Past, mixed-timezone and over-long bookings are rejected.
- Website loads spaces from the API and keeps the gallery. Next.js updated.
- Mobile uses material_ui and has Explore and inquiry screens.

Not verified: API tests, web build, Flutter analyze and test, Docker and PostgreSQL.
