import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.schemas.user import UserRead


class HomeworkAttachmentCreate(BaseModel):
    file_name: str = Field(min_length=1, max_length=255)
    file_url: str = Field(min_length=1, max_length=500)
    file_type: str = Field(min_length=1, max_length=120)


class HomeworkAttachmentRead(HomeworkAttachmentCreate):
    id: int
    homework_id: int

    model_config = ConfigDict(from_attributes=True)


class HomeworkBase(BaseModel):
    title: str = Field(min_length=1, max_length=255)
    content: str = ""
    video_bvid: str | None = Field(default=None, max_length=32)
    deadline: datetime.datetime


class HomeworkCreate(HomeworkBase):
    attachments: list[HomeworkAttachmentCreate] = Field(default_factory=list)


class HomeworkUpdate(BaseModel):
    title: str | None = Field(default=None, min_length=1, max_length=255)
    content: str | None = None
    video_bvid: str | None = Field(default=None, max_length=32)
    deadline: datetime.datetime | None = None
    attachments: list[HomeworkAttachmentCreate] | None = None


class HomeworkRead(HomeworkBase):
    id: int
    class_id: int
    created_at: datetime.datetime
    attachments: list[HomeworkAttachmentRead] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class ReminderCreate(BaseModel):
    remind_at: datetime.datetime


class ReminderRead(BaseModel):
    id: int
    homework_id: int
    user_id: int
    remind_at: datetime.datetime
    is_sent: bool

    model_config = ConfigDict(from_attributes=True)


class ReminderDetailRead(ReminderRead):
    homework: HomeworkRead
    user: UserRead

    model_config = ConfigDict(from_attributes=True)


class UploadRead(BaseModel):
    file_name: str = Field(min_length=1, max_length=255)
    file_url: str = Field(min_length=1, max_length=500)
    file_type: str = Field(min_length=1, max_length=120)
