from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.api.deps import get_current_active_user, get_db
from app.models.homework import HomeworkSubmission
from app.models.user import User
from app.schemas.submission_schemas import (
    CorrectionUpdate,
    SubmissionCreate,
    SubmissionDetailRead,
    SubmissionUpdate,
)
from app.services.submission_service import (
    correct_submission,
    get_submission_with_access,
    list_submissions,
    revise_submission,
    submit_homework,
)

router = APIRouter()


@router.post("/homework/{homework_id}/submit", response_model=SubmissionDetailRead, status_code=status.HTTP_201_CREATED)
def submit_homework_endpoint(
    homework_id: int,
    payload: SubmissionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> HomeworkSubmission:
    return submit_homework(db, homework_id, payload, current_user)


@router.get("/homework/{homework_id}/submissions", response_model=list[SubmissionDetailRead])
def list_homework_submissions(
    homework_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> list[HomeworkSubmission]:
    return list_submissions(db, homework_id, current_user)


@router.get("/submissions/{submission_id}", response_model=SubmissionDetailRead)
def get_submission_detail(
    submission_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> HomeworkSubmission:
    return get_submission_with_access(db, submission_id, current_user)


@router.put("/submissions/{submission_id}/correct", response_model=SubmissionDetailRead)
def correct_submission_endpoint(
    submission_id: int,
    payload: CorrectionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> HomeworkSubmission:
    return correct_submission(db, submission_id, payload, current_user)


@router.post("/submissions/{submission_id}/revise", response_model=SubmissionDetailRead)
def revise_submission_endpoint(
    submission_id: int,
    payload: SubmissionUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) -> HomeworkSubmission:
    return revise_submission(db, submission_id, payload, current_user)
