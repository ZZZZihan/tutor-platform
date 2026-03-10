from fastapi import HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select
from sqlalchemy.orm import Session, selectinload
from datetime import datetime, timedelta

from app.models.classroom import Class, ClassMember, ClassMemberRole
from app.models.homework import Homework, HomeworkAttachment, ReviewReminder
from app.models.user import User
from app.schemas.homework_schemas import HomeworkCreate, HomeworkUpdate, ReminderCreate
from app.services.class_service import can_manage_class, get_class_for_member, require_teacher


def create_homework(db: Session, class_id: int, payload: HomeworkCreate, current_user: User) -> Homework:
    require_teacher(current_user)
    classroom = _get_class_with_members(db, class_id)
    if not can_manage_class(classroom, current_user):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed to assign homework")

    homework = Homework(
        class_id=class_id,
        title=payload.title,
        content=payload.content,
        video_bvid=payload.video_bvid,
        deadline=payload.deadline,
    )
    homework.attachments = [HomeworkAttachment(**attachment.model_dump()) for attachment in payload.attachments]
    db.add(homework)
    db.commit()
    db.refresh(homework)

    # 自动为班级成员创建复习提醒（截止前1天）
    _create_auto_reminders(db, homework, classroom.members)

    return get_homework_with_access(db, homework.id, current_user)


def _create_auto_reminders(db: Session, homework: Homework, members: list) -> None:
    """为班级成员自动创建复习提醒"""
    # 计算提醒时间：截止前1天
    deadline = homework.deadline
    if deadline.tzinfo is not None:
        remind_at = deadline.replace(tzinfo=None) - timedelta(days=1)
    else:
        remind_at = deadline - timedelta(days=1)

    # 只在提醒时间还没过期时创建
    if remind_at > datetime.now():
        for member in members:
            if member.role == ClassMemberRole.MEMBER:  # 只为普通成员创建提醒
                reminder = ReviewReminder(
                    homework_id=homework.id,
                    user_id=member.user_id,
                    remind_at=remind_at,
                    is_sent=False,
                )
                db.add(reminder)
        db.commit()


def list_homework(db: Session, class_id: int, current_user: User) -> list[Homework]:
    _ = get_class_for_member(db, class_id, current_user.id)
    statement = (
        select(Homework)
        .where(Homework.class_id == class_id)
        .options(selectinload(Homework.attachments))
        .order_by(Homework.deadline.asc(), Homework.id.desc())
    )
    return list(db.scalars(statement).all())


def get_homework_with_access(db: Session, homework_id: int, current_user: User) -> Homework:
    homework = _get_homework(db, homework_id)
    _ = get_class_for_member(db, homework.class_id, current_user.id)
    return homework


def update_homework(db: Session, homework_id: int, payload: HomeworkUpdate, current_user: User) -> Homework:
    require_teacher(current_user)
    homework = _get_homework(db, homework_id)
    classroom = _get_class_with_members(db, homework.class_id)
    if not can_manage_class(classroom, current_user):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed to update homework")

    for field in ("title", "content", "video_bvid", "deadline"):
        value = getattr(payload, field)
        if value is not None:
            setattr(homework, field, value)
    if payload.attachments is not None:
        homework.attachments = [HomeworkAttachment(**attachment.model_dump()) for attachment in payload.attachments]

    db.add(homework)
    db.commit()
    db.refresh(homework)
    return get_homework_with_access(db, homework.id, current_user)


def delete_homework(db: Session, homework_id: int, current_user: User) -> None:
    require_teacher(current_user)
    homework = _get_homework(db, homework_id)
    classroom = _get_class_with_members(db, homework.class_id)
    if not can_manage_class(classroom, current_user):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed to delete homework")
    db.delete(homework)
    db.commit()


def create_reminder(db: Session, homework_id: int, payload: ReminderCreate, current_user: User) -> ReviewReminder:
    homework = get_homework_with_access(db, homework_id, current_user)
    reminder = ReviewReminder(homework_id=homework.id, user_id=current_user.id, remind_at=payload.remind_at)
    db.add(reminder)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Reminder already exists") from exc
    db.refresh(reminder)
    return get_reminder(db, reminder.id, current_user.id)


def list_my_reminders(db: Session, current_user: User) -> list[ReviewReminder]:
    statement = (
        select(ReviewReminder)
        .where(ReviewReminder.user_id == current_user.id)
        .options(
            selectinload(ReviewReminder.user),
            selectinload(ReviewReminder.homework).selectinload(Homework.attachments),
        )
        .order_by(ReviewReminder.remind_at.asc(), ReviewReminder.id.desc())
    )
    return list(db.scalars(statement).all())


def delete_reminder(db: Session, reminder_id: int, current_user: User) -> None:
    reminder = get_reminder(db, reminder_id, current_user.id)
    db.delete(reminder)
    db.commit()


def get_reminder(db: Session, reminder_id: int, user_id: int) -> ReviewReminder:
    statement = (
        select(ReviewReminder)
        .where(ReviewReminder.id == reminder_id)
        .options(
            selectinload(ReviewReminder.user),
            selectinload(ReviewReminder.homework).selectinload(Homework.attachments),
        )
    )
    reminder = db.scalar(statement)
    if reminder is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Reminder not found")
    if reminder.user_id != user_id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed to access this reminder")
    return reminder


def _get_class_with_members(db: Session, class_id: int) -> Class:
    statement = (
        select(Class)
        .where(Class.id == class_id)
        .options(selectinload(Class.members).selectinload(ClassMember.user))
    )
    classroom = db.scalar(statement)
    if classroom is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Class not found")
    return classroom


def _get_homework(db: Session, homework_id: int) -> Homework:
    statement = (
        select(Homework)
        .where(Homework.id == homework_id)
        .options(selectinload(Homework.attachments))
    )
    homework = db.scalar(statement)
    if homework is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Homework not found")
    return homework
