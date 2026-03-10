import datetime

from fastapi import HTTPException, status
from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session, selectinload

from app.models.classroom import Class, ClassMember
from app.models.homework import Homework, HomeworkSubmission, HomeworkSubmissionStatus
from app.models.user import User, UserRole
from app.schemas.submission_schemas import CorrectionUpdate, SubmissionCreate, SubmissionUpdate
from app.services.class_service import can_manage_class, get_class_for_member


def submit_homework(db: Session, homework_id: int, payload: SubmissionCreate, current_user: User) -> HomeworkSubmission:
    _require_student(current_user)
    homework = _get_homework(db, homework_id)
    _ = get_class_for_member(db, homework.class_id, current_user.id)
    _ensure_homework_not_expired(homework)

    submission = HomeworkSubmission(
        homework_id=homework_id,
        student_id=current_user.id,
        content=payload.content,
        attachments=[attachment.model_dump() for attachment in payload.attachments],
        status=HomeworkSubmissionStatus.PENDING,
    )
    db.add(submission)
    try:
        db.commit()
    except IntegrityError as exc:
        db.rollback()
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Homework already submitted") from exc
    db.refresh(submission)
    return get_submission_with_access(db, submission.id, current_user)


def list_submissions(db: Session, homework_id: int, current_user: User) -> list[HomeworkSubmission]:
    homework = _get_homework(db, homework_id)
    _require_teacher_for_homework(db, homework, current_user)

    statement = (
        select(HomeworkSubmission)
        .where(HomeworkSubmission.homework_id == homework_id)
        .options(selectinload(HomeworkSubmission.student))
        .order_by(HomeworkSubmission.submitted_at.desc(), HomeworkSubmission.id.desc())
    )
    return list(db.scalars(statement).all())


def get_submission_with_access(db: Session, submission_id: int, current_user: User) -> HomeworkSubmission:
    submission = _get_submission(db, submission_id)
    homework = _get_homework(db, submission.homework_id)
    if submission.student_id == current_user.id:
        return submission
    if can_manage_class(_get_class_with_members(db, homework.class_id), current_user):
        return submission
    raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed to access this submission")


def correct_submission(
    db: Session,
    submission_id: int,
    payload: CorrectionUpdate,
    current_user: User,
) -> HomeworkSubmission:
    submission = _get_submission(db, submission_id)
    homework = _get_homework(db, submission.homework_id)
    _require_teacher_for_homework(db, homework, current_user)

    target_status = payload.status or HomeworkSubmissionStatus.CORRECTED
    if target_status != HomeworkSubmissionStatus.CORRECTED:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Only corrected status is allowed")
    if submission.status not in {HomeworkSubmissionStatus.PENDING, HomeworkSubmissionStatus.REVISED}:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Only pending or revised submissions can be corrected",
        )

    submission.status = target_status
    if payload.score is not None:
        submission.score = payload.score
    if payload.correction is not None:
        submission.correction = payload.correction
    if target_status == HomeworkSubmissionStatus.CORRECTED:
        submission.corrected_at = payload.corrected_at or datetime.datetime.now(datetime.UTC)
    else:
        submission.corrected_at = None

    db.add(submission)
    db.commit()
    db.refresh(submission)
    return get_submission_with_access(db, submission.id, current_user)


def revise_submission(
    db: Session,
    submission_id: int,
    payload: SubmissionUpdate,
    current_user: User,
) -> HomeworkSubmission:
    _require_student(current_user)
    submission = _get_submission(db, submission_id)
    if submission.student_id != current_user.id:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Students can only revise their own submissions")
    homework = _get_homework(db, submission.homework_id)
    _ensure_homework_not_expired(homework)

    if payload.content is not None:
        submission.content = payload.content
    if payload.attachments is not None:
        submission.attachments = [attachment.model_dump() for attachment in payload.attachments]
    submission.status = HomeworkSubmissionStatus.REVISED
    submission.score = None
    submission.correction = ""
    submission.corrected_at = None
    submission.submitted_at = datetime.datetime.now(datetime.UTC)

    db.add(submission)
    db.commit()
    db.refresh(submission)
    return get_submission_with_access(db, submission.id, current_user)


def _require_student(user: User) -> None:
    if user.roles not in {UserRole.STUDENT, UserRole.ADMIN}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Student role required")


def _require_teacher_for_homework(db: Session, homework: Homework, current_user: User) -> None:
    if current_user.roles not in {UserRole.TEACHER, UserRole.ADMIN}:
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Teacher role required")
    classroom = _get_class_with_members(db, homework.class_id)
    if not can_manage_class(classroom, current_user):
        raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not allowed to manage this homework")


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


def _get_submission(db: Session, submission_id: int) -> HomeworkSubmission:
    statement = (
        select(HomeworkSubmission)
        .where(HomeworkSubmission.id == submission_id)
        .options(selectinload(HomeworkSubmission.student))
    )
    submission = db.scalar(statement)
    if submission is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Submission not found")
    return submission


def _ensure_homework_not_expired(homework: Homework) -> None:
    # Compare as naive datetimes to handle timezone differences in database
    now = datetime.datetime.now()
    deadline = homework.deadline
    if deadline.tzinfo is not None:
        deadline = deadline.replace(tzinfo=None)
    if now > deadline:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Homework deadline has passed")
