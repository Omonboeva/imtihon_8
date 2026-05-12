from fastapi import APIRouter
from app.api.v1.endpoints.auth import router as auth_router
from app.api.v1.endpoints.profile import router as profile_router
from app.api.v1.endpoints.resume import router as resume_router
from app.api.v1.endpoints.vacancy import router as vacancy_router
from app.api.v1.endpoints.apply import router as apply_router
from app.api.v1.endpoints.other import (
    favorites_router, notifications_router, admin_router
)

api_router = APIRouter()

api_router.include_router(auth_router)
api_router.include_router(profile_router)
api_router.include_router(resume_router)
api_router.include_router(vacancy_router)
api_router.include_router(apply_router)
api_router.include_router(favorites_router)
api_router.include_router(notifications_router)
api_router.include_router(admin_router)
