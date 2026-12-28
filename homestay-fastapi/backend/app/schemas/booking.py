from datetime import datetime, timedelta, timezone
from pydantic import BaseModel, ConfigDict, Field, field_validator, model_validator

from app.schemas.place import PlaceOut


class BookingCreate(BaseModel):
    place_id: int
    check_in: datetime
    check_out: datetime
    guests: int = Field(default=1, ge=1)

    @field_validator("check_in", "check_out")
    @classmethod
    def to_naive_utc(cls, value: datetime) -> datetime:
        # The columns are timezone-naive, so store every date as UTC.
        if value.tzinfo:
            value = value.astimezone(timezone.utc).replace(tzinfo=None)
        return value

    @model_validator(mode="after")
    def check_out_after_check_in(self):
        if self.check_out <= self.check_in:
            raise ValueError("check_out must be after check_in")
        # One day of slack: a visitor's "today" can be "yesterday" in UTC.
        earliest = datetime.now(timezone.utc).date() - timedelta(days=1)
        if self.check_in.date() < earliest:
            raise ValueError("check_in can't be in the past")
        return self


class BookingOut(BaseModel):
    id: int
    place_id: int
    user_id: int
    check_in: datetime
    check_out: datetime
    guests: int
    price: float
    status: str
    payment_status: str
    place: PlaceOut | None = None

    model_config = ConfigDict(from_attributes=True)
