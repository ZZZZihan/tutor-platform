from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, get_db
from app.models.homework import Homework
from app.models.user import User
from app.schemas.homework_schemas import HomeworkCreate, HomeworkRead, HomeworkUpdate
from app.services.homework_service import create_homework, delete_homework, get_homework_with_access, list_homework, update_homework

router = APIRouter()


@router.post("/classes/{class_id}/homework", response_model=HomeworkRead, status_code=status.HTTP_201_CREATED)
def create_homework_endpoint(
    class_id: int,
    payload: HomeworkCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Homework:
    return create_homework(db, class_id, payload, current_user)


@router.get("/classes/{class_id}/homework", response_model=list[HomeworkRead])
def list_class_homework(
    class_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> list[Homework]:
    return list_homework(db, class_id, current_user)


@router.get("/homework/{homework_id}", response_model=HomeworkRead)
def get_homework_detail(
    homework_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Homework:
    return get_homework_with_access(db, homework_id, current_user)


@router.put("/homework/{homework_id}", response_model=HomeworkRead)
def update_homework_endpoint(
    homework_id: int,
    payload: HomeworkUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> Homework:
    return update_homework(db, homework_id, payload, current_user)


@router.delete("/homework/{homework_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_homework_endpoint(
    homework_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> None:
    delete_homework(db, homework_id, current_user)
