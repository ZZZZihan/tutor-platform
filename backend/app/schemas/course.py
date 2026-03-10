from decimal import Decimal

from pydantic import BaseModel, ConfigDict, computed_field

from app.models.course import VideoProvider
from app.schemas.user import UserRead


class CourseLessonRead(BaseModel):
    id: int
    chapter_id: int | None
    title: str
    content: str
    sort_order: int
    video_provider: VideoProvider
    video_source_id: str | None
    video_url: str | None

    model_config = ConfigDict(from_attributes=True)

    @computed_field
    @property
    def embed_url(self) -> str | None:
        if self.video_provider == VideoProvider.BILIBILI and self.video_source_id:
            if self.video_source_id.lower().startswith("bv"):
                return f"https://player.bilibili.com/player.html?bvid={self.video_source_id}&page=1"
            if self.video_source_id.lower().startswith("av"):
                aid = self.video_source_id[2:]
                return f"https://player.bilibili.com/player.html?aid={aid}&page=1"
        return self.video_url


class CourseChapterRead(BaseModel):
    id: int
    title: str
    sort_order: int
    lessons: list[CourseLessonRead] = []

    model_config = ConfigDict(from_attributes=True)


class CourseRead(BaseModel):
    id: int
    title: str
    description: str
    subject: str
    grade_level: str
    price: Decimal
    teacher_id: int
    is_published: bool
    teacher: UserRead

    model_config = ConfigDict(from_attributes=True)


class CourseDetailRead(CourseRead):
    chapters: list[CourseChapterRead] = []
    lessons: list[CourseLessonRead] = []
