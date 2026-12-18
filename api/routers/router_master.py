from fastapi import APIRouter

from routers import (
    router_admin,
    router_auth,
    router_calificacion,
    router_health,
    router_localidad,
    router_perfil,
    router_rol,
    router_solicitudes,
    router_usuario,
    router_vehiculos,
    router_viaje,
)

router = APIRouter()

router.include_router(router_health.router)
router.include_router(router_admin.router)
router.include_router(router_solicitudes.router)
router.include_router(router_calificacion.router)
router.include_router(router_auth.router)
router.include_router(router_viaje.router)
router.include_router(router_perfil.router)
router.include_router(router_usuario.router)
router.include_router(router_rol.router)
router.include_router(router_localidad.router)
router.include_router(router_vehiculos.router)
