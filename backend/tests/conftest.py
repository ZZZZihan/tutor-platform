import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import StaticPool

from app.core.auth import create_access_token, hash_password
from app.models.user import User
from app.models import *  # Import all models to register them


# Create an in-memory SQLite database for testing
TEST_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture(scope="function")
def engine():
    """Create a test database engine."""
    engine = create_engine(
        TEST_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    from app.core.database import Base
    Base.metadata.create_all(bind=engine)
    yield engine
    Base.metadata.drop_all(bind=engine)
    engine.dispose()


@pytest.fixture(scope="function")
def db_session(engine):
    """Create a database session for a test."""
    Session = sessionmaker(bind=engine)
    session = Session()

    # Create users in this session
    teacher = User(
        email="teacher@example.com",
        full_name="Teacher User",
        hashed_password=hash_password("password123"),
        roles="TEACHER",
        is_active=True,
    )
    student = User(
        email="student@example.com",
        full_name="Student User",
        hashed_password=hash_password("password123"),
        roles="STUDENT",
        is_active=True,
    )
    another_student = User(
        email="student2@example.com",
        full_name="Another Student",
        hashed_password=hash_password("password123"),
        roles="STUDENT",
        is_active=True,
    )
    session.add(teacher)
    session.add(student)
    session.add(another_student)
    session.commit()
    session.refresh(teacher)
    session.refresh(student)
    session.refresh(another_student)

    # Store user IDs for fixtures
    session.app_context = {
        "teacher_user": {"id": teacher.id, "email": teacher.email, "full_name": teacher.full_name, "roles": teacher.roles.value},
        "student_user": {"id": student.id, "email": student.email, "full_name": student.full_name, "roles": student.roles.value},
        "another_student_user": {"id": another_student.id, "email": another_student.email, "full_name": another_student.full_name, "roles": another_student.roles.value},
    }

    yield session

    session.rollback()
    session.close()


@pytest.fixture
def teacher_user(db_session: Session) -> dict:
    """Get teacher user from session."""
    return db_session.app_context["teacher_user"]


@pytest.fixture
def student_user(db_session: Session) -> dict:
    """Get student user from session."""
    return db_session.app_context["student_user"]


@pytest.fixture
def another_student_user(db_session: Session) -> dict:
    """Get another student user from session."""
    return db_session.app_context["another_student_user"]


@pytest.fixture
def outsider_token(another_student_user: dict) -> str:
    """Generate JWT token for outsider (third student not in the class)."""
    return create_access_token(str(another_student_user["id"]))


@pytest.fixture
def outsider_headers(outsider_token: str) -> dict:
    """Headers with outsider auth (student not in the class)."""
    return {"Authorization": f"Bearer {outsider_token}"}


@pytest.fixture
def teacher_token(teacher_user: dict) -> str:
    """Generate JWT token for teacher."""
    return create_access_token(str(teacher_user["id"]))


@pytest.fixture
def student_token(student_user: dict) -> str:
    """Generate JWT token for student."""
    return create_access_token(str(student_user["id"]))


@pytest.fixture
def teacher_headers(teacher_token: str) -> dict:
    """Headers with teacher auth."""
    return {"Authorization": f"Bearer {teacher_token}"}


@pytest.fixture
def student_headers(student_token: str) -> dict:
    """Headers with student auth."""
    return {"Authorization": f"Bearer {student_token}"}


@pytest.fixture
def future_deadline() -> str:
    """Return a deadline in the future."""
    from datetime import datetime, timedelta, UTC
    return (datetime.now(UTC) + timedelta(days=7)).isoformat()


@pytest.fixture
def past_deadline() -> str:
    """Return a deadline in the past."""
    from datetime import datetime, timedelta, UTC
    return (datetime.now(UTC) - timedelta(days=1)).isoformat()


@pytest.fixture(scope="function")
def client(db_session: Session):
    """Create a test client with overridden database dependency."""
    from app.api import deps
    from main import app

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[deps.get_db] = override_get_db

    with TestClient(app) as c:
        yield c

    app.dependency_overrides.clear()
