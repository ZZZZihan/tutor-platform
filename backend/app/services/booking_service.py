from fastapi import HTTPException
from sqlalchemy.orm import Session

from app.models.booking import Booking
from app.models.course import Course
from app.models.teacher import Teacher
from app.models.user import User
from app.schemas.booking import BookingCreate


def create_booking(db: Session, payload: BookingCreate) -> Booking:
    student = db.get(User, payload.student_id)
    teacher_user = db.get(User, payload.teacher_id)
    teacher_profile = db.query(Teacher).filter(Teacher.user_id == payload.teacher_id).first()

    if student is None:
        raise HTTPException(status_code=404, detail="Student not found")
    if teacher_user is None or teacher_profile is None:
        raise HTTPException(status_code=404, detail="Teacher not found")

    if payload.course_id is not None:
        course = db.get(Course, payload.course_id)
        if course is None:
            raise HTTPException(status_code=404, detail="Course not found")
        if course.teacher_id != payload.teacher_id:
            raise HTTPException(status_code=400, detail="Course does not belong to the selected teacher")

    booking = Booking(**payload.model_dump())
    db.add(booking)
    db.commit()
    db.refresh(booking)
    return booking
