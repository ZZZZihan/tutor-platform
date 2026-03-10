import datetime

from pydantic import BaseModel, ConfigDict, Field

from app.models.classroom import ClassMemberRole


class ClassMemberUserRead(BaseModel):
    id: int
    full_name: str = Field(max_length=255)

    model_config = ConfigDict(from_attributes=True)


class ClassBase(BaseModel):
    name: str = Field(min_length=1, max_length=255)
    description: str = ""


class ClassCreate(ClassBase):
    invite_code: str = Field(min_length=4, max_length=64)


class ClassUpdate(BaseModel):
    name: str | None = Field(default=None, min_length=1, max_length=255)
    description: str | None = None
    invite_code: str | None = Field(default=None, min_length=4, max_length=64)


class ClassJoinRequest(BaseModel):
    invite_code: str = Field(min_length=4, max_length=64)


class ClassMemberRead(BaseModel):
    id: int
    class_id: int
    user_id: int
    role: ClassMemberRole
    joined_at: datetime.datetime
    user: ClassMemberUserRead

    model_config = ConfigDict(from_attributes=True)


class ClassRead(ClassBase):
    id: int
    teacher_id: int
    created_at: datetime.datetime
    members: list[ClassMemberRead] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class ClassAdminRead(ClassRead):
    invite_code: str

    model_config = ConfigDict(from_attributes=True)
