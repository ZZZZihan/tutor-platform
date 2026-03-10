from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload

from app.api.deps import get_db
from app.models.course import Course, CourseChapter
from app.schemas.course import CourseDetailRead, CourseRead

router = APIRouter()


@router.get("", response_model=list[CourseRead])
def list_courses(db: Session = Depends(get_db)) -> list[Course]:
    statement = (
        select(Course)
        .options(selectinload(Course.teacher), selectinload(Course.lessons))
        .order_by(Course.id)
    )
    return list(db.scalars(statement).all())


@router.get("/{course_id}", response_model=CourseDetailRead)
def get_course(course_id: int, db: Session = Depends(get_db)) -> Course:
    statement = (
        select(Course)
        .where(Course.id == course_id)
        .options(
            selectinload(Course.teacher),
            selectinload(Course.chapters).selectinload(CourseChapter.lessons),
            selectinload(Course.lessons),
        )
    )
    course = db.scalar(statement)
    if course is None:
        raise HTTPException(status_code=404, detail="Course not found")
    return course
