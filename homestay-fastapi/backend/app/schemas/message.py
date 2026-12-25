from datetime import datetime
from pydantic import BaseModel, ConfigDict, field_validator


class MessageCreate(BaseModel):
    recipient_id: int
    text: str
    place_id: int | None = None

    @field_validator("text")
    @classmethod
    def not_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Message cannot be empty")
        return value


class Contact(BaseModel):
    user_id: int
    name: str


class Conversation(Contact):
    last_text: str
    last_at: datetime | None = None


class MessageOut(BaseModel):
    id: int
    sender_id: int
    recipient_id: int
    place_id: int | None = None
    text: str
    read: bool
    created_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
