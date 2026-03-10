import enum
from decimal import Decimal

from sqlalchemy import Boolean, Enum, ForeignKey, Numeric, String, Text
from sqlalchemy.ext.hybrid import hybrid_property
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class VideoProvider(str, enum.Enum):
    BILIBILI = "bilibili"
    CUSTOM = "custom"


class Course(Base):
    __tablename__ = "courses"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    description: Mapped[str] = mapped_column(Text, default="", nullable=False)
    subject: Mapped[str] = mapped_column(String(120), nullable=False)
    grade_level: Mapped[str] = mapped_column(String(120), nullable=False)
    price: Mapped[Decimal] = mapped_column(Numeric(10, 2), default=0, nullable=False)
    teacher_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False)
    is_published: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    teacher = relationship("User", back_populates="taught_courses")
    chapters = relationship("CourseChapter", back_populates="course", cascade="all, delete-orphan")
    lessons = relationship("CourseLesson", back_populates="course", cascade="all, delete-orphan")


class CourseChapter(Base):
    __tablename__ = "course_chapters"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"), nullable=False)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    sort_order: Mapped[int] = mapped_column(default=0, nullable=False)

    course = relationship("Course", back_populates="chapters")
    lessons = relationship("CourseLesson", back_populates="chapter", cascade="all, delete-orphan")


class CourseLesson(Base):
    __tablename__ = "course_lessons"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    course_id: Mapped[int] = mapped_column(ForeignKey("courses.id"), nullable=False)
    chapter_id: Mapped[int | None] = mapped_column(ForeignKey("course_chapters.id"), nullable=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False)
    content: Mapped[str] = mapped_column(Text, default="", nullable=False)
    sort_order: Mapped[int] = mapped_column(default=0, nullable=False)
    video_provider: Mapped[VideoProvider] = mapped_column(
        Enum(VideoProvider, native_enum=False),
        default=VideoProvider.CUSTOM,
        nullable=False,
    )
    video_source_id: Mapped[str | None] = mapped_column(String(120), nullable=True)
    video_url: Mapped[str | None] = mapped_column(String(500), nullable=True)

    course = relationship("Course", back_populates="lessons")
    chapter = relationship("CourseChapter", back_populates="lessons")

    @hybrid_property
    def embed_url(self) -> str | None:
        if self.video_provider == VideoProvider.BILIBILI and self.video_source_id:
            if self.video_source_id.lower().startswith("bv"):
                return f"https://player.bilibili.com/player.html?bvid={self.video_source_id}&page=1"
            if self.video_source_id.lower().startswith("av"):
                return f"https://player.bilibili.com/player.html?aid={self.video_source_id[2:]}&page=1"
        return self.video_url
