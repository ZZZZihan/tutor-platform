"""Pydantic schemas."""

from app.schemas.class_schemas import (
    ClassAdminRead,
    ClassCreate,
    ClassMemberRead,
    ClassRead,
    ClassUpdate,
)
from app.schemas.homework_schemas import (
    HomeworkAttachmentCreate,
    HomeworkAttachmentRead,
    HomeworkCreate,
    HomeworkRead,
    HomeworkUpdate,
)
from app.schemas.submission_schemas import (
    CorrectionUpdate,
    SubmissionAttachment,
    SubmissionCreate,
    SubmissionRead,
    SubmissionUpdate,
)

__all__ = [
    "ClassAdminRead",
    "ClassCreate",
    "ClassMemberRead",
    "ClassRead",
    "ClassUpdate",
    "HomeworkAttachmentCreate",
    "HomeworkAttachmentRead",
    "HomeworkCreate",
    "HomeworkRead",
    "HomeworkUpdate",
    "CorrectionUpdate",
    "SubmissionAttachment",
    "SubmissionCreate",
    "SubmissionRead",
    "SubmissionUpdate",
]
