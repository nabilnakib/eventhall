from datetime import datetime, timedelta, timezone
from pydantic import BaseModel, ConfigDict, EmailStr, Field, model_validator

def check_interval(start: datetime, end: datetime):
    # Timezone check first: comparing naive with aware datetimes raises TypeError (HTTP 500).
    if start.tzinfo is None or end.tzinfo is None:
        raise ValueError("Date/time values must include a timezone offset")
    if end <= start:
        raise ValueError("End time must be after start time")
    if start <= datetime.now(timezone.utc):
        raise ValueError("Start time must be in the future")
    if end - start > timedelta(days=7):
        raise ValueError("A booking cannot be longer than 7 days")

class SpaceOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    name: str
    description: str
    seated_capacity: int | None
    standing_capacity: int | None

class InquiryCreate(BaseModel):
    event_type: str = Field(min_length=2, max_length=80)
    preferred_start: datetime
    preferred_end: datetime
    guest_count: int = Field(gt=0, le=100000)
    contact_name: str = Field(min_length=2, max_length=160)
    contact_email: EmailStr
    message: str = Field(default="", max_length=4000)
    @model_validator(mode="after")
    def valid_interval(self):
        check_interval(self.preferred_start, self.preferred_end)
        self.preferred_start = self.preferred_start.astimezone(timezone.utc)
        self.preferred_end = self.preferred_end.astimezone(timezone.utc)
        return self

class InquiryCreated(BaseModel):
    reference: str
    status: str
    message: str

class AvailabilityOut(BaseModel):
    available: bool
    space_id: int
    message: str

class HoldCreate(BaseModel):
    space_id: int
    event_type: str = Field(min_length=2, max_length=80)
    start_at: datetime
    end_at: datetime
    guest_count: int = Field(gt=0, le=100000)
    contact_name: str = Field(min_length=2, max_length=160)
    contact_email: EmailStr
    @model_validator(mode="after")
    def valid_interval(self):
        check_interval(self.start_at, self.end_at)
        self.start_at = self.start_at.astimezone(timezone.utc)
        self.end_at = self.end_at.astimezone(timezone.utc)
        return self

class HoldOut(BaseModel):
    reference: str
    status: str
    hold_expires_at: datetime
    message: str
