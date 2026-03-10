from datetime import datetime

from pydantic import BaseModel, ConfigDict

from app.models.booking import BookingStatus
from app.schemas.course import CourseRead


class BookingBase(BaseModel):
    student_id: int
    teacher_id: int
    course_id: int | None = None
    scheduled_at: datetime
    duration_minutes: int = 60
    status: BookingStatus = BookingStatus.PENDING
    notes: str = ""
    meeting_link: str | None = None


class BookingCreate(BookingBase):
    pass


class BookingRead(BookingBase):
    id: int
    course: CourseRead | None = None

    model_config = ConfigDict(from_attributes=True)
