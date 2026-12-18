from fastapi import APIRouter

from controllers import health as health_controller

router = APIRouter(tags=["Health"])


@router.get("/health")
def health() -> dict:
    return health_controller.obtener_estado()
