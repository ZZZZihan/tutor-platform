from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session, joinedload

from app.api.deps import get_current_active_user, get_db
from app.models.teacher import Teacher
from app.models.user import UserRole
from app.schemas.teacher import TeacherCreate, TeacherRead
from app.services.teacher_service import create_teacher_profile

router = APIRouter()


@router.post("", response_model=TeacherRead, status_code=status.HTTP_201_CREATED)
def create_teacher(
    payload: TeacherCreate,
    db: Session = Depends(get_db),
    current_user=Depends(get_current_active_user),
) -> Teacher:
    if current_user.roles not in {UserRole.ADMIN, UserRole.TEACHER}:
        raise HTTPException(status_code=403, detail="Teacher profile creation is restricted")
    return create_teacher_profile(db, payload)


@router.get("", response_model=list[TeacherRead])
def list_teachers(db: Session = Depends(get_db)) -> list[Teacher]:
    statement = select(Teacher).options(joinedload(Teacher.user)).order_by(Teacher.id)
    return list(db.scalars(statement).all())


@router.get("/{teacher_id}", response_model=TeacherRead)
def get_teacher(teacher_id: int, db: Session = Depends(get_db)) -> Teacher:
    statement = select(Teacher).where(Teacher.id == teacher_id).options(joinedload(Teacher.user))
    teacher = db.scalar(statement)
    if teacher is None:
        raise HTTPException(status_code=404, detail="Teacher not found")
    return teacher
