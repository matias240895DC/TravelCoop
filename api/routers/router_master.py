from fastapi import APIRouter

from routers import router_health

router = APIRouter()

router.include_router(router_health.router)
