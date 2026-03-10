import datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

from app.models.homework import HomeworkSubmissionStatus
from app.schemas.user import UserRead


class SubmissionAttachment(BaseModel):
    file_name: str = Field(min_length=1, max_length=255)
    file_url: str = Field(min_length=1, max_length=500)
    file_type: str = Field(min_length=1, max_length=120)


class SubmissionBase(BaseModel):
    content: str = ""
    attachments: list[SubmissionAttachment] = Field(default_factory=list)


class SubmissionCreate(SubmissionBase):
    pass


class SubmissionUpdate(BaseModel):
    content: str | None = None
    attachments: list[SubmissionAttachment] | None = None


class CorrectionUpdate(BaseModel):
    status: Literal[HomeworkSubmissionStatus.CORRECTED] | None = None
    score: int | None = Field(default=None, ge=0, le=100)
    correction: str | None = None
    corrected_at: datetime.datetime | None = None


class SubmissionRead(SubmissionBase):
    id: int
    homework_id: int
    student_id: int
    status: HomeworkSubmissionStatus
    score: int | None = Field(default=None, ge=0, le=100)
    correction: str
    submitted_at: datetime.datetime
    corrected_at: datetime.datetime | None

    model_config = ConfigDict(from_attributes=True)


class SubmissionDetailRead(SubmissionRead):
    student: UserRead

    model_config = ConfigDict(from_attributes=True)
