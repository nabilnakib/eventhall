from contextlib import asynccontextmanager
from datetime import datetime, timedelta, timezone
from collections import defaultdict, deque
from secrets import compare_digest
from time import monotonic
from uuid import uuid4
from fastapi import Depends, FastAPI, Header, HTTPException, Request
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select, update
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from .config import settings
from .db import Base, engine, get_db
from .models import Allocation, Inquiry, Reservation, Resource, Space, Venue
from .schemas import AvailabilityOut, HoldCreate, HoldOut, InquiryCreate, InquiryCreated, SpaceOut

@asynccontextmanager
async def lifespan(app: FastAPI):
    if engine.dialect.name == "sqlite": Base.metadata.create_all(bind=engine)
    yield

app = FastAPI(title="EventHall API", version="0.2.0", openapi_url="/api/v1/openapi.json", docs_url="/docs", lifespan=lifespan)
app.add_middleware(CORSMiddleware, allow_origins=[o.strip() for o in settings.cors_origins.split(",")], allow_credentials=True, allow_methods=["GET", "POST"], allow_headers=["Content-Type", "Authorization", "X-Staff-Key"])

@app.middleware("http")
async def request_id(request: Request, call_next):
    response = await call_next(request)
    response.headers["X-Request-ID"] = request.headers.get("X-Request-ID", str(uuid4()))
    return response

def require_staff(x_staff_key: str = Header(default="")):
    # Temporary guard until real sign-in and roles exist.
    if not settings.staff_api_key or not compare_digest(x_staff_key.encode(), settings.staff_api_key.encode()):
        raise HTTPException(401, "Staff access is required")

# Per-process limiter; use a shared store when running several instances.
_hits: dict[str, deque] = defaultdict(deque)

def rate_limit(request: Request):
    now, q = monotonic(), _hits[request.client.host if request.client else "unknown"]
    while q and now - q[0] > 60:
        q.popleft()
    if len(q) >= settings.inquiries_per_minute:
        raise HTTPException(429, "Too many requests. Please wait a minute and try again.")
    q.append(now)

@app.get("/health")
def health(): return {"status": "ok"}

@app.get("/api/v1/spaces", response_model=list[SpaceOut])
def list_spaces(db: Session = Depends(get_db)):
    return db.scalars(select(Space).where(Space.is_published.is_(True)).order_by(Space.id)).all()

@app.post("/api/v1/inquiries", response_model=InquiryCreated, status_code=201, dependencies=[Depends(rate_limit)])
def create_inquiry(payload: InquiryCreate, db: Session = Depends(get_db)):
    ref = "EH-I-" + uuid4().hex[:10].upper()
    row = Inquiry(reference=ref, event_type=payload.event_type, preferred_start=payload.preferred_start, preferred_end=payload.preferred_end,
                  guest_count=payload.guest_count, contact_name=payload.contact_name, contact_email=str(payload.contact_email), message=payload.message)
    db.add(row); db.commit()
    return InquiryCreated(reference=ref, status="received", message="Your inquiry has been received. This is not a reservation or date confirmation.")

def _utc(value: datetime) -> datetime:
    return value.astimezone(timezone.utc)

def _expire_holds(db: Session, now: datetime):
    expired = db.scalars(select(Reservation).where(Reservation.status == "held", Reservation.hold_expires_at <= now)).all()
    for row in expired:
        row.status = "expired"
        db.execute(update(Allocation).where(Allocation.reservation_id == row.id).values(active=False))

def _space_resources(db: Session, space_id: int):
    return db.scalars(select(Resource).where(Resource.space_id == space_id, Resource.is_active.is_(True)).order_by(Resource.id)).all()

def _space_valid(db: Session, space_id: int, guests: int):
    space = db.get(Space, space_id)
    if not space or not space.is_published: raise HTTPException(404, "Space not found")
    limits = [n for n in (space.seated_capacity, space.standing_capacity) if n is not None]
    if limits and guests > max(limits): raise HTTPException(422, "Guest count exceeds this space's published capacity")
    resources = _space_resources(db, space_id)
    if not resources: raise HTTPException(409, "This space is not configured for booking yet")
    return resources

def _conflicts(db: Session, resource_ids: list[int], start: datetime, end: datetime):
    rows = db.scalars(select(Allocation).where(Allocation.resource_id.in_(resource_ids), Allocation.active.is_(True), Allocation.start_at < end, Allocation.end_at > start)).all()
    return bool(rows)

@app.get("/api/v1/availability", response_model=AvailabilityOut)
def check_availability(space_id: int, start_at: datetime, end_at: datetime, guest_count: int, db: Session = Depends(get_db)):
    if start_at.tzinfo is None or end_at.tzinfo is None or end_at <= start_at or start_at <= datetime.now(timezone.utc): raise HTTPException(422, "Provide a valid timezone-aware time range")
    if guest_count <= 0: raise HTTPException(422, "guest_count must be positive")
    now = datetime.now(timezone.utc); _expire_holds(db, now); db.commit()
    resources = _space_valid(db, space_id, guest_count)
    free = not _conflicts(db, [r.id for r in resources], _utc(start_at), _utc(end_at))
    return AvailabilityOut(available=free, space_id=space_id, message="This time appears available; it is not reserved." if free else "This space is unavailable for the selected time.")

@app.post("/api/v1/reservations/holds", response_model=HoldOut, status_code=201, dependencies=[Depends(require_staff)])
def create_hold(payload: HoldCreate, db: Session = Depends(get_db)):
    start, end = _utc(payload.start_at), _utc(payload.end_at)
    if end <= start: raise HTTPException(422, "Invalid booking interval")
    now = datetime.now(timezone.utc); _expire_holds(db, now)
    resources = _space_valid(db, payload.space_id, payload.guest_count)
    ids = [r.id for r in resources]
    # SQLite uses this application-level check for local development. PostgreSQL's exclusion
    # constraint in migration 0002 is the final concurrency guard in deployed environments.
    if _conflicts(db, ids, start, end):
        db.rollback(); raise HTTPException(409, "This time is no longer available. Please choose another date or space.")
    expiry = now + timedelta(minutes=15)
    ref = "EH-H-" + uuid4().hex[:12].upper()
    row = Reservation(reference=ref, space_id=payload.space_id, event_type=payload.event_type, start_at=start, end_at=end,
                      guest_count=payload.guest_count, contact_name=payload.contact_name, contact_email=str(payload.contact_email),
                      status="held", hold_expires_at=expiry)
    db.add(row); db.flush()
    for resource in resources:
        db.add(Allocation(resource_id=resource.id, reservation_id=row.id, start_at=start, end_at=end, active=True, kind="hold"))
    try:
        db.commit()
    except IntegrityError:
        db.rollback(); raise HTTPException(409, "This time was just taken. Please choose another date or space.")
    return HoldOut(reference=ref, status="held", hold_expires_at=expiry, message="Temporary hold created for 15 minutes. This is not a confirmed reservation.")

@app.get("/api/v1/reservations/{reference}", dependencies=[Depends(require_staff)])
def get_reservation(reference: str, db: Session = Depends(get_db)):
    _expire_holds(db, datetime.now(timezone.utc)); db.commit()
    row = db.scalar(select(Reservation).where(Reservation.reference == reference))
    if not row: raise HTTPException(404, "Reservation not found")
    return {"reference": row.reference, "space_id": row.space_id, "event_type": row.event_type, "start_at": row.start_at,
            "end_at": row.end_at, "guest_count": row.guest_count, "status": row.status, "hold_expires_at": row.hold_expires_at,
            "message": "A hold is temporary and is not a confirmed reservation."}
