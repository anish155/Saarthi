from fastapi import APIRouter

router = APIRouter()

@router.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "Saarthi Trust Platform",
        "version": "0.1.0"
    }
