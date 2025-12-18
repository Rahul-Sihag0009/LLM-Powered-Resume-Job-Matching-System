from fastapi import APIRouter

from app.utils.config import get_settings


router = APIRouter()


@router.get("", summary="Health check")
def health_check() -> dict:
    """
    Basic health check endpoint.

    In a more advanced setup, this can probe dependencies like the database,
    FAISS index, and embedding backend.
    """
    settings = get_settings()
    return {
        "status": "ok",
        "app_name": settings.app_name,
        "environment": settings.env,
    }


