import json
from typing import Any

import redis
from redis.exceptions import RedisError

from config.settings import settings

_cliente_redis: redis.Redis | None = None


def _obtener_cliente() -> redis.Redis:
    """Devuelve una única instancia reutilizable del cliente Redis."""
    global _cliente_redis
    if _cliente_redis is None:
        _cliente_redis = redis.Redis(
            host=settings.redis_host,
            port=settings.redis_port,
            db=settings.redis_db,
            decode_responses=True,
            socket_connect_timeout=1,
            socket_timeout=1,
        )
    return _cliente_redis


def obtener_cache_raw(clave: str) -> str | None:
    """Lee un string JSON crudo desde Redis sin deserializar. None si falta o falla."""
    try:
        dato = _obtener_cliente().get(clave)
        return str(dato) if dato is not None else None
    except RedisError:
        return None


def guardar_cache_raw(clave: str, contenido_json: str, ttl_segundos: int) -> None:
    """Guarda un string JSON ya serializado en Redis con vencimiento (TTL)."""
    try:
        _obtener_cliente().setex(clave, ttl_segundos, contenido_json)
    except RedisError:
        return


def obtener_cache(clave: str) -> Any | None:
    """Lee un valor JSON desde Redis. Si no existe o Redis no responde, devuelve None."""
    try:
        dato = _obtener_cliente().get(clave)
        if dato is None:
            return None
        return json.loads(str(dato))
    except (RedisError, ValueError):
        return None


def guardar_cache(clave: str, valor: Any, ttl_segundos: int) -> None:
    """Guarda un valor serializable a JSON en Redis con vencimiento (TTL)."""
    try:
        _obtener_cliente().setex(clave, ttl_segundos, json.dumps(valor))
    except (RedisError, TypeError, ValueError):
        return


def invalidar_prefijo(prefijo: str) -> None:
    """Elimina todas las claves de Redis que empiezan con el prefijo indicado."""
    try:
        cliente = _obtener_cliente()
        claves = list(cliente.scan_iter(match=f"{prefijo}*"))
        if claves:
            cliente.delete(*claves)
    except RedisError:
        return
