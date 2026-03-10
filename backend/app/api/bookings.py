from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_active_user, get_db
from app.models.booking import Booking
from app.schemas.booking import BookingCreate, BookingRead
from app.services.booking_service import create_booking

router = APIRouter()


@router.post("", response_model=BookingRead, status_code=status.HTTP_201_CREATED)
def create_booking_endpoint(
    payload: BookingCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user),
) -> Booking:
    if current_user.id != payload.student_id:
        raise HTTPException(status_code=403, detail="Students can only create their own bookings")
    return create_booking(db, payload)


@router.get("", response_model=list[BookingRead])
def list_bookings(
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user),
) -> list[Booking]:
    statement = (
        select(Booking)
        .where(or_(Booking.student_id == current_user.id, Booking.teacher_id == current_user.id))
        .options(joinedload(Booking.course))
        .order_by(Booking.scheduled_at)
    )
    return list(db.scalars(statement).all())


@router.get("/{booking_id}", response_model=BookingRead)
def get_booking(
    booking_id: int,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user),
) -> Booking:
    statement = (
        select(Booking)
        .where(Booking.id == booking_id)
        .options(joinedload(Booking.course))
    )
    booking = db.scalar(statement)
    if booking is None:
        raise HTTPException(status_code=404, detail="Booking not found")
    if current_user.id not in {booking.student_id, booking.teacher_id}:
        raise HTTPException(status_code=403, detail="Not allowed to access this booking")
    return booking
