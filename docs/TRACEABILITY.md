# Requirements traceability — initial audit

Statuses follow the blueprint: NOT STARTED, IN PROGRESS, IMPLEMENTED, TESTED, BLOCKED. `TESTED` is used only where an automated test was actually executed.

| Blueprint area | Current implementation | Status | Evidence / gap |
|---|---|---|---|
| Shared presentation/API/data architecture | Next.js, FastAPI, PostgreSQL Compose foundation | IMPLEMENTED | Source under `apps/`; not production deployed |
| Public venue discovery | Responsive landing page; explicitly replaceable sample content | IMPLEMENTED | `apps/web/app/page.tsx` |
| Public space API | Published-space read endpoint and schema | IMPLEMENTED | `GET /api/v1/spaces`; no production venue records |
| Inquiry submission | Validated API, generated reference, explicit non-reservation acknowledgement | IMPLEMENTED | `POST /api/v1/inquiries` |
| PostgreSQL booking conflict constraint | Resource allocation table with GiST exclusion constraint | IMPLEMENTED | Alembic `0001_initial.py`; not yet wired to reservation service |
| Customer portal and OIDC | Not implemented | NOT STARTED | Requires identity provider configuration and account workflows |
| Staff dashboard and RBAC/MFA | Not implemented | NOT STARTED | No staff API or identity integration yet |
| Quotes/versioning/holds/reservations | Schema foundation only for resource allocations | IN PROGRESS | State machines and service/API workflows remain |
| Hosted payments/webhooks/refunds | Not implemented; intentionally disabled | BLOCKED | Requires selected regional provider and credentials/policies |
| Email/push/Celery/outbox | Not implemented | NOT STARTED | Queue, worker, delivery adapters and transactional outbox remain |
| Private documents/object storage | Not implemented | NOT STARTED | Requires storage provider and access policies |
| Flutter Android/iOS | Shared Flutter app starter and four-tab navigation | IN PROGRESS | API client, auth, journeys, links, push, builds remain |
| Automated API tests | Health, inquiry and timezone validation tests authored | IN PROGRESS | Execution evidence recorded in handover; PostgreSQL concurrency tests pending |
| Deployment/CI/monitoring/backups | Local Docker Compose foundation only | IN PROGRESS | Staging/production, CI/CD, monitoring, backup restore not done |

## Audit notes

- The supplied 23-page blueprint is the primary specification. It calls for one shared backend/database, approval-based bookings, public inquiries without mandatory accounts, Flutter for Android/iOS, and PostgreSQL-enforced overlap protection.
- The blueprint assumes one initial venue, one or more rentable spaces, staff approval, and optional online deposits; venue-specific policies and local legal/payment decisions remain owner-confirmation items.
- No existing source repository was attached. This implementation therefore starts a new repository rather than modifying or replacing unavailable prior work.
