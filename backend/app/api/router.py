from fastapi import APIRouter

from app.api.endpoints import chat, health, search

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(chat.router)
api_router.include_router(search.router)
