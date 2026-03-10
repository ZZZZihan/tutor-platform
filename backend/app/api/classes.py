from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, get_db
from app.models.classroom import Class
from app.models.user import User
from app.schemas.class_schemas import ClassAdminRead, ClassCreate, ClassJoinRequest, ClassMemberRead, ClassRead, ClassUpdate
from app.services.class_service import (
    create_class,
    delete_class,
    get_class_for_member,
    get_owned_or_managed_class,
    join_class_by_invite_code,
    list_my_classes,
    remove_class_member,
    serialize_class_for_user,
    serialize_classes_for_user,
    update_class,
)

router = APIRouter()


@router.post("", response_model=ClassAdminRead | ClassRead, status_code=status.HTTP_201_CREATED)
def create_class_endpoint(
    payload: ClassCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> ClassAdminRead | ClassRead:
    classroom = create_class(db, payload, current_user)
    return serialize_class_for_user(classroom, current_user.id)


@router.get("", response_model=list[ClassAdminRead | ClassRead])
def list_classes(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> list[ClassAdminRead | ClassRead]:
    classrooms = list_my_classes(db, current_user)
    return serialize_classes_for_user(classrooms, current_user.id)


@router.post("/join", response_model=ClassAdminRead | ClassRead)
def join_class(
    payload: ClassJoinRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> ClassAdminRead | ClassRead:
    classroom = join_class_by_invite_code(db, payload, current_user)
    return serialize_class_for_user(classroom, current_user.id)


@router.get("/{class_id}", response_model=ClassAdminRead | ClassRead)
def get_class_detail(
    class_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> ClassAdminRead | ClassRead:
    classroom = get_class_for_member(db, class_id, current_user.id)
    return serialize_class_for_user(classroom, current_user.id)


@router.put("/{class_id}", response_model=ClassAdminRead | ClassRead)
def update_class_endpoint(
    class_id: int,
    payload: ClassUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> ClassAdminRead | ClassRead:
    classroom = get_owned_or_managed_class(db, class_id, current_user)
    updated = update_class(db, classroom, payload)
    return serialize_class_for_user(updated, current_user.id)


@router.delete("/{class_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_class_endpoint(
    class_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> None:
    classroom = get_owned_or_managed_class(db, class_id, current_user)
    delete_class(db, classroom, current_user)


@router.delete("/{class_id}/members/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def remove_member(
    class_id: int,
    user_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> None:
    classroom = get_owned_or_managed_class(db, class_id, current_user)
    remove_class_member(db, classroom, user_id)


@router.get("/{class_id}/members", response_model=list[ClassMemberRead])
def list_class_members(
    class_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> list[ClassMemberRead]:
    classroom = get_class_for_member(db, class_id, current_user.id)
    return classroom.members
