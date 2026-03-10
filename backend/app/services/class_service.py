from fastapi import HTTPException, status
from sqlalchemy import or_, select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.models.classroom import Class, ClassMember, ClassMemberRole
from app.models.user import User, UserRole
from app.schemas.class_schemas import ClassAdminRead, ClassCreate, ClassJoinRequest, ClassRead, ClassUpdate


def require_teacher(user: User) -> None:
    if user.roles not in {UserRole.TEACHER, UserRole.ADMIN}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Teacher role required")


def get_class_for_member(db: Session, class_id: int, user_id: int) -> Class:
    statement = (
        select(Class)
        .where(Class.id == class_id)
        .options(selectinload(Class.members).selectinload(ClassMember.user))
    )
    classroom = db.scalar(statement)
    if classroom is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Class not found")
    if not _is_class_member(classroom, user_id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed to access this class")
    return classroom


def get_owned_or_managed_class(db: Session, class_id: int, current_user: User) -> Class:
    statement = (
        select(Class)
        .where(Class.id == class_id)
        .options(selectinload(Class.members).selectinload(ClassMember.user))
    )
    classroom = db.scalar(statement)
    if classroom is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Class not found")
    if not can_manage_class(classroom, current_user):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed to manage this class")
    return classroom


def create_class(db: Session, payload: ClassCreate, current_user: User) -> Class:
    require_teacher(current_user)
    _ensure_invite_code_available(db, payload.invite_code)

    classroom = Class(
        name=payload.name,
        description=payload.description,
        teacher_id=current_user.id,
        invite_code=payload.invite_code,
    )
    classroom.members.append(ClassMember(user_id=current_user.id, role=ClassMemberRole.OWNER))
    db.add(classroom)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise _translate_class_integrity_error(exc) from exc
    db.refresh(classroom)
    return get_class_for_member(db, classroom.id, current_user.id)


def list_my_classes(db: Session, current_user: User) -> list[Class]:
    statement = (
        select(Class)
        .join(ClassMember, ClassMember.class_id == Class.id)
        .where(or_(Class.teacher_id == current_user.id, ClassMember.user_id == current_user.id))
        .options(selectinload(Class.members).selectinload(ClassMember.user))
        .order_by(Class.created_at.desc(), Class.id.desc())
    )
    return list(db.scalars(statement).unique().all())


def update_class(db: Session, classroom: Class, payload: ClassUpdate) -> Class:
    if payload.invite_code is not None and payload.invite_code != classroom.invite_code:
        _ensure_invite_code_available(db, payload.invite_code)
        classroom.invite_code = payload.invite_code
    if payload.name is not None:
        classroom.name = payload.name
    if payload.description is not None:
        classroom.description = payload.description

    db.add(classroom)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise _translate_class_integrity_error(exc) from exc
    db.refresh(classroom)
    return get_class_for_member(db, classroom.id, classroom.teacher_id)


def delete_class(db: Session, classroom: Class, current_user: User) -> None:
    if not is_class_owner(classroom, current_user.id):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Only class owner can delete the class")
    db.delete(classroom)
    db.commit()


def join_class_by_invite_code(db: Session, payload: ClassJoinRequest, current_user: User) -> Class:
    statement = (
        select(Class)
        .where(Class.invite_code == payload.invite_code)
        .options(selectinload(Class.members).selectinload(ClassMember.user))
    )
    classroom = db.scalar(statement)
    if classroom is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Invalid invite code")
    if _is_class_member(classroom, current_user.id):
        return classroom

    classroom.members.append(ClassMember(user_id=current_user.id, role=ClassMemberRole.MEMBER))
    db.add(classroom)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User is already a class member") from exc
    db.refresh(classroom)
    return get_class_for_member(db, classroom.id, current_user.id)


def remove_class_member(db: Session, classroom: Class, user_id: int) -> None:
    member = next((item for item in classroom.members if item.user_id == user_id), None)
    if member is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Class member not found")
    if member.role == ClassMemberRole.OWNER:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Cannot remove class owner")
    db.delete(member)
    db.commit()


def can_manage_class(classroom: Class, current_user: User) -> bool:
    if current_user.id == classroom.teacher_id and current_user.roles in {UserRole.TEACHER, UserRole.ADMIN}:
        return True
    return any(
        member.user_id == current_user.id and member.role in {ClassMemberRole.OWNER, ClassMemberRole.ADMIN}
        for member in classroom.members
    )


def is_class_owner(classroom: Class, user_id: int) -> bool:
    return any(member.user_id == user_id and member.role == ClassMemberRole.OWNER for member in classroom.members)


def _is_class_member(classroom: Class, user_id: int) -> bool:
    return any(member.user_id == user_id for member in classroom.members)


def _ensure_invite_code_available(db: Session, invite_code: str) -> None:
    existing = db.scalar(select(Class).where(Class.invite_code == invite_code))
    if existing is not None:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Invite code already exists")


def serialize_class_for_user(classroom: Class, user_id: int) -> ClassAdminRead | ClassRead:
    if _is_class_manager(classroom, user_id):
        return ClassAdminRead.model_validate(classroom)
    return ClassRead.model_validate(classroom)


def serialize_classes_for_user(classrooms: list[Class], user_id: int) -> list[ClassAdminRead | ClassRead]:
    return [serialize_class_for_user(classroom, user_id) for classroom in classrooms]


def _is_class_manager(classroom: Class, user_id: int) -> bool:
    return any(
        member.user_id == user_id and member.role in {ClassMemberRole.OWNER, ClassMemberRole.ADMIN}
        for member in classroom.members
    )


def _translate_class_integrity_error(exc: IntegrityError) -> HTTPException:
    detail = str(getattr(exc, "orig", exc)).lower()
    if "invite_code" in detail or "classes.invite_code" in detail:
        return HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Invite code already exists")
    if "uq_class_members_class_user" in detail or "class_members" in detail:
        return HTTPException(status_code=status.HTTP_409_CONFLICT, detail="User is already a class member")
    return HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Class data conflicts with existing records")
