from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import and_, or_
from sqlalchemy.orm import Session

from app.database import get_db
from app.deps import get_current_user
from app.models import Message, Notification, Place, User
from app.schemas.message import Contact, Conversation, MessageCreate, MessageOut

router = APIRouter(prefix="/api/messages", tags=["messages"])


@router.post("", response_model=MessageOut, status_code=201)
def send_message(payload: MessageCreate, db: Session = Depends(get_db),
                 current: User = Depends(get_current_user)):
    if payload.recipient_id == current.id:
        raise HTTPException(status_code=422, detail="You can't message yourself")
    if db.get(User, payload.recipient_id) is None:
        raise HTTPException(status_code=404, detail="Recipient not found")
    if payload.place_id is not None and db.get(Place, payload.place_id) is None:
        raise HTTPException(status_code=404, detail="Place not found")
    msg = Message(
        sender_id=current.id, recipient_id=payload.recipient_id,
        place_id=payload.place_id, text=payload.text,
    )
    db.add(msg)
    db.add(Notification(
        user_id=payload.recipient_id, type="message",
        title=f"New message from {current.name}",
        body=payload.text[:60],
    ))
    db.commit()
    db.refresh(msg)
    return msg


# Inbox: one entry per person, most recent conversation first.
@router.get("", response_model=list[Conversation])
def inbox(db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    mine = (db.query(Message)
            .filter(or_(Message.sender_id == current.id, Message.recipient_id == current.id))
            # id breaks ties: SQLite timestamps only have one-second precision.
            .order_by(Message.created_at.desc(), Message.id.desc()).all())
    latest: dict[int, Message] = {}
    for msg in mine:
        other = msg.recipient_id if msg.sender_id == current.id else msg.sender_id
        latest.setdefault(other, msg)
    names = dict(db.query(User.id, User.name).filter(User.id.in_(latest)).all())
    return [Conversation(user_id=other, name=names[other], last_text=m.text, last_at=m.created_at)
            for other, m in latest.items()]


# Name of someone you can message. Limited to hosts and existing conversation
# partners so that user ids can't be walked to list everyone's name.
@router.get("/contacts/{other_id}", response_model=Contact)
def contact(other_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    is_host = db.query(Place.id).filter(Place.owner_id == other_id).first()
    has_thread = db.query(Message.id).filter(or_(
        and_(Message.sender_id == current.id, Message.recipient_id == other_id),
        and_(Message.sender_id == other_id, Message.recipient_id == current.id),
    )).first()
    user = db.get(User, other_id)
    if user is None or not (is_host or has_thread):
        raise HTTPException(status_code=404, detail="User not found")
    return Contact(user_id=user.id, name=user.name)


# Thread of messages between the current user and another user.
@router.get("/{other_id}", response_model=list[MessageOut])
def thread(other_id: int, db: Session = Depends(get_db), current: User = Depends(get_current_user)):
    msgs = (db.query(Message).filter(or_(
        and_(Message.sender_id == current.id, Message.recipient_id == other_id),
        and_(Message.sender_id == other_id, Message.recipient_id == current.id),
    )).order_by(Message.created_at.asc(), Message.id.asc()).all())
    return msgs
