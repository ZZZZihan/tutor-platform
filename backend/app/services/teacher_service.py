from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.models.teacher import Teacher
from app.models.user import User, UserRole
from app.schemas.teacher import TeacherCreate


def create_teacher_profile(db: Session, payload: TeacherCreate) -> Teacher:
    user = db.get(User, payload.user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="User not found")

    existing = db.scalar(select(Teacher).where(Teacher.user_id == payload.user_id))
    if existing:
        raise HTTPException(status_code=409, detail="Teacher profile already exists")

    if user.roles == UserRole.STUDENT:
        user.roles = UserRole.TEACHER

    teacher = Teacher(**payload.model_dump())
    db.add(teacher)
    db.commit()
    db.refresh(teacher)
    return teacher
