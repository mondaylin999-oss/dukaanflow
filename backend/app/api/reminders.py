from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import get_current_business
from app.db.session import get_db
from app.models import Business, Reminder
from app.schemas.catalog import ReminderCreate, ReminderUpdate
from app.services.reminders import refresh_reminders

router = APIRouter(prefix="/api/reminders", tags=["reminders"])


@router.get("")
def list_reminders(business: Business = Depends(get_current_business), db: Session = Depends(get_db)):
    refresh_reminders(db, business.id)
    db.commit()
    reminders = (
        db.query(Reminder)
        .filter(Reminder.business_id == business.id)
        .order_by(Reminder.due_at.asc())
        .all()
    )
    return [
        {
            "id": reminder.id,
            "reminder_type": reminder.reminder_type,
            "title": reminder.title,
            "message": reminder.message,
            "due_at": reminder.due_at,
            "related_type": reminder.related_type,
            "related_id": reminder.related_id,
            "status": reminder.status,
            "created_at": reminder.created_at,
        }
        for reminder in reminders
    ]


@router.post("")
def create_reminder(
    payload: ReminderCreate,
    business: Business = Depends(get_current_business),
    db: Session = Depends(get_db),
):
    reminder = Reminder(business_id=business.id, **payload.model_dump())
    db.add(reminder)
    db.commit()
    db.refresh(reminder)
    return reminder


@router.patch("/{reminder_id}")
def update_reminder(
    reminder_id: int,
    payload: ReminderUpdate,
    business: Business = Depends(get_current_business),
    db: Session = Depends(get_db),
):
    reminder = (
        db.query(Reminder)
        .filter(Reminder.id == reminder_id, Reminder.business_id == business.id)
        .first()
    )
    if not reminder:
        raise HTTPException(status_code=404, detail="Reminder not found")
    for key, value in payload.model_dump(exclude_unset=True).items():
        setattr(reminder, key, value)
    db.commit()
    db.refresh(reminder)
    return reminder
