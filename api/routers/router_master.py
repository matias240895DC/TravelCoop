
from fastapi import APIRouter

from routers import router_admin, router_health

router = APIRouter()

router.include_router(router_health.router)
router.include_router(router_admin.router)