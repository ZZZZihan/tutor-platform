from decimal import Decimal

from pydantic import BaseModel, ConfigDict

from app.schemas.user import UserRead


class TeacherBase(BaseModel):
    user_id: int
    headline: str = ""
    bio: str = ""
    expertise: str = ""
    hourly_rate: Decimal = Decimal("0")
    is_verified: bool = False


class TeacherCreate(TeacherBase):
    pass


class TeacherRead(TeacherBase):
    id: int
    user: UserRead

    model_config = ConfigDict(from_attributes=True)
