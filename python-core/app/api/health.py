"""Health check routes."""

from fastapi import APIRouter

router = APIRouter(tags=["health"])


@router.get("/health")
def health() -> dict[str, str]:
    """Liveness probe used by P0 gate (T-E0-02)."""
    return {"status": "UP", "service": "python-core"}