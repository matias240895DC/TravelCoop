from services import health as health_service


def obtener_estado() -> dict:
    return health_service.obtener_estado()
