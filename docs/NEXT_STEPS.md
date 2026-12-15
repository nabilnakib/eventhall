# EventHall development status

## Completed in this delivery
- Existing inquiry endpoint and public spaces endpoint retained.
- Added Resource, Reservation, and Allocation models.
- Added capacity validation and availability endpoint.
- Added 15-minute temporary reservation holds and reference lookup.
- Added expiry reconciliation during availability/hold requests.
- Added Alembic migration `0002_booking_engine` with PostgreSQL exclusion constraint.
- Added booking API tests for overlap, adjacent intervals, and capacity.

## Remaining backend work
1. Authentication, customer ownership, staff roles, MFA, and authorization.
2. Durable scheduled hold expiration and transactional notification outbox.
3. Quotes and immutable quote versions, terms acceptance, staff approval.
4. Reservation confirmation transaction and change/cancellation flows.
5. Hosted payment checkout, signed webhooks, refunds, and payment exception handling.
6. Idempotency keys, audit events, rate limiting, and operational reporting.

## Remaining application work
- Customer portal and staff dashboard.
- Complete public pages, gallery management, content, and accessibility review.
- Complete Flutter customer and staff journeys.
- Integration, security, concurrency, device, and deployment testing.

## Important limitations
The temporary-hold API is an unauthenticated development milestone. Do not expose it publicly or use it to accept real payments/bookings until identity, authorization, PostgreSQL migrations, payment verification, confirmation rules, and production tests are complete. Sample venue and space records must be replaced with verified venue data.
