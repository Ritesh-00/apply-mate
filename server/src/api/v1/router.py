from fastapi import APIRouter

from src.api.v1 import auth, health, jobs, outreach, resumes

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(auth.router)
api_router.include_router(resumes.router)
api_router.include_router(jobs.router)
api_router.include_router(outreach.router)
