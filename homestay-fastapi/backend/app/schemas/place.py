from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class PlaceCreate(BaseModel):
    title: str = Field(min_length=1)
    address: str = Field(min_length=1)
    description: str = ""
    price: float = Field(gt=0)
    max_guests: int = Field(default=1, ge=1)
    photo: str = ""


class PlaceOut(BaseModel):
    id: int
    owner_id: int
    title: str
    address: str
    description: str
    price: float
    max_guests: int
    photo: str
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
