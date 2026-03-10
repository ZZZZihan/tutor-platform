from fastapi import APIRouter

from app.api.bookings import router as bookings_router
from app.api.classes import router as classes_router
from app.api.courses import router as courses_router
from app.api.homework import router as homework_router
from app.api.reminders import router as reminders_router
from app.api.submissions import router as submissions_router
from app.api.teachers import router as teachers_router
from app.api.upload import router as upload_router
from app.api.users import router as users_router

api_router = APIRouter()
api_router.include_router(users_router, prefix="/users", tags=["users"])
api_router.include_router(courses_router, prefix="/courses", tags=["courses"])
api_router.include_router(teachers_router, prefix="/teachers", tags=["teachers"])
api_router.include_router(bookings_router, prefix="/bookings", tags=["bookings"])
api_router.include_router(classes_router, prefix="/classes", tags=["classes"])
api_router.include_router(homework_router, tags=["homework"])
api_router.include_router(submissions_router, tags=["submissions"])
api_router.include_router(reminders_router, tags=["reminders"])
api_router.include_router(upload_router, prefix="/upload", tags=["upload"])
