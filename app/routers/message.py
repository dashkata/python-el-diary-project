from datetime import datetime, timezone
from fastapi import APIRouter, Depends, HTTPException

from app.dependencies import DB, get_current_user
from app.models.message import Message
from app.models.user.user import User
from app.schemas.message import MessageCreate, MessageResponse


router = APIRouter(prefix="/messages", tags=["messages"])


@router.post("/", response_model=MessageResponse)
def send_message(
    data: MessageCreate, db: DB, current_user: User = Depends(get_current_user)
):
    receiver = db.query(User).filter(User.id == data.receiver_id).first()
    if not receiver:
        raise HTTPException(status_code=404, detail="Receiver not found")

    message = Message(
        sender_id=current_user.id,
        receiver_id=receiver.id,
        message=data.message,
        created_at=datetime.now(timezone.utc),
    )

    db.add(message)
    db.commit()
    db.refresh(message)
    return message


@router.get("/inbox", response_model=list[MessageResponse])
def get_inbox(db: DB, current_user: User = Depends(get_current_user)):
    return db.query(Message).filter(Message.receiver_id == current_user.id).all()


@router.get("/sent", response_model=list[MessageResponse])
def get_sent(db: DB, current_user: User = Depends(get_current_user)):
    return db.query(Message).filter(Message.sender_id == current_user.id).all()
