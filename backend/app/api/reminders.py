from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, get_db
from app.models.homework import ReviewReminder
from app.models.user import User
from app.schemas.homework_schemas import ReminderCreate, ReminderDetailRead
from app.services.homework_service import create_reminder, delete_reminder, list_my_reminders

router = APIRouter()


@router.post("/homework/{homework_id}/reminders", response_model=ReminderDetailRead, status_code=status.HTTP_201_CREATED)
def create_reminder_endpoint(
    homework_id: int,
    payload: ReminderCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> ReviewReminder:
    return create_reminder(db, homework_id, payload, current_user)


@router.get("/reminders", response_model=list[ReminderDetailRead])
def list_reminders(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> list[ReviewReminder]:
    return list_my_reminders(db, current_user)


@router.delete("/reminders/{reminder_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_reminder_endpoint(
    reminder_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> None:
    delete_reminder(db, reminder_id, current_user)
