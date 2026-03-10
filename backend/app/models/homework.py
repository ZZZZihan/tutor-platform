import datetime
import enum

from sqlalchemy import (
    JSON,
    Boolean,
    CheckConstraint,
    DateTime,
    Enum,
    ForeignKey,
    Index,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.core.database import Base


class HomeworkSubmissionStatus(str, enum.Enum):
    PENDING = "pending"
    CORRECTED = "corrected"
    REVISED = "revised"


class Homework(Base):
    __tablename__ = "homeworks"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    class_id: Mapped[int] = mapped_column(ForeignKey("classes.id"), nullable=False, index=True)
    title: Mapped[str] = mapped_column(String(255), nullable=False, index=True)
    content: Mapped[str] = mapped_column(Text, default="", nullable=False)
    video_bvid: Mapped[str | None] = mapped_column(String(32), nullable=True)
    deadline: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    created_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.datetime.now(datetime.UTC),
        nullable=False,
    )

    classroom = relationship("Class", back_populates="homeworks")
    attachments = relationship("HomeworkAttachment", back_populates="homework", cascade="all, delete-orphan")
    submissions = relationship("HomeworkSubmission", back_populates="homework", cascade="all, delete-orphan")
    review_reminders = relationship(
        "ReviewReminder",
        back_populates="homework",
        cascade="all, delete-orphan",
    )


class HomeworkAttachment(Base):
    __tablename__ = "homework_attachments"

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    homework_id: Mapped[int] = mapped_column(ForeignKey("homeworks.id"), nullable=False, index=True)
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_url: Mapped[str] = mapped_column(String(500), nullable=False)
    file_type: Mapped[str] = mapped_column(String(120), nullable=False)

    homework = relationship("Homework", back_populates="attachments")


class HomeworkSubmission(Base):
    __tablename__ = "homework_submissions"
    __table_args__ = (
        UniqueConstraint("homework_id", "student_id", name="uq_homework_student_submission"),
        CheckConstraint("score IS NULL OR (score >= 0 AND score <= 100)", name="ck_homework_submissions_score_range"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    homework_id: Mapped[int] = mapped_column(ForeignKey("homeworks.id"), nullable=False, index=True)
    student_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    content: Mapped[str] = mapped_column(Text, default="", nullable=False)
    attachments: Mapped[list[dict[str, str]]] = mapped_column(JSON, default=list, nullable=False)
    status: Mapped[HomeworkSubmissionStatus] = mapped_column(
        Enum(HomeworkSubmissionStatus, native_enum=False),
        default=HomeworkSubmissionStatus.PENDING,
        nullable=False,
    )
    score: Mapped[int | None] = mapped_column(Integer, nullable=True)
    correction: Mapped[str] = mapped_column(Text, default="", nullable=False)
    submitted_at: Mapped[datetime.datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.datetime.now(datetime.UTC),
        nullable=False,
    )
    corrected_at: Mapped[datetime.datetime | None] = mapped_column(DateTime(timezone=True), nullable=True)

    homework = relationship("Homework", back_populates="submissions")
    student = relationship("User")


class ReviewReminder(Base):
    __tablename__ = "review_reminders"
    __table_args__ = (
        Index("ix_review_reminders_user_is_sent_remind_at", "user_id", "is_sent", "remind_at"),
        UniqueConstraint("homework_id", "user_id", "remind_at", name="uq_review_reminders_homework_user_remind_at"),
    )

    id: Mapped[int] = mapped_column(primary_key=True, index=True)
    homework_id: Mapped[int] = mapped_column(ForeignKey("homeworks.id"), nullable=False, index=True)
    user_id: Mapped[int] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    remind_at: Mapped[datetime.datetime] = mapped_column(DateTime(timezone=True), nullable=False)
    is_sent: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    homework = relationship("Homework", back_populates="review_reminders")
    user = relationship("User")
