import logging
import time

from fastapi import Response
from pydantic import TypeAdapter
from sqlalchemy.orm import Session

from config.helpers import cache
from config.settings import settings
from schemas.localidad import ImportacionLocalidades, LocalidadResponse
from schemas.paginado import Paginado
from services import localidad as localidad_service

logger = logging.getLogger("uvicorn")
_LISTA_LOCALIDADES_ADAPTER = TypeAdapter(list[LocalidadResponse])


def _clave_lista(
    nombre: str | None,
    provincia: str | None,
    limit: int,
    offset: int,
) -> str:
    n = localidad_service.normalizar_texto_busqueda(nombre)
    p = localidad_service.normalizar_texto_busqueda(provincia)
    return f"{localidad_service.PREFIJO_CACHE_LOCALIDADES}lista:n={n}:p={p}:l={limit}:o={offset}"


def _clave_todas(nombre: str | None, provincia: str | None) -> str:
    n = localidad_service.normalizar_texto_busqueda(nombre)
    p = localidad_service.normalizar_texto_busqueda(provincia)
    return f"{localidad_service.PREFIJO_CACHE_LOCALIDADES}todas:n={n}:p={p}"


def _clave_detalle(id_localidad: int) -> str:
    return f"{localidad_service.PREFIJO_CACHE_LOCALIDADES}id:{id_localidad}"


def _json_response(contenido_json: str) -> Response:
    return Response(content=contenido_json, media_type="application/json")


def _precargar_todas_en_redis(db: Session) -> str:
    """Serializa todas las localidades desde BD y guarda el JSON listo en Redis."""
    t0 = time.perf_counter()
    localidades = localidad_service.listar_todas_localidades(
        db=db, nombre=None, provincia=None
    )
    items = [LocalidadResponse.model_validate(loc) for loc in localidades]
    contenido_json = _LISTA_LOCALIDADES_ADAPTER.dump_json(items).decode("utf-8")
    clave = _clave_todas(nombre=None, provincia=None)
    cache.guardar_cache_raw(clave, contenido_json, settings.cache_ttl_localidades)
    ms = (time.perf_counter() - t0) * 1000
    kb = len(contenido_json.encode("utf-8")) / 1024
    logger.info(
        "[LOCALIDADES][PRECARGA REDIS] clave=%s | %d items | %.1f KB | %.1f ms",
        clave,
        len(items),
        kb,
        ms,
    )
    return contenido_json


def importar_localidades(db: Session) -> ImportacionLocalidades:
    t_total = time.perf_counter()
    resultado = localidad_service.importar_localidades(db=db)
    # Precarga inmediatamente el snapshot completo en Redis tras importar.
    _precargar_todas_en_redis(db)
    ms_total = (time.perf_counter() - t_total) * 1000
    logger.info("[LOCALIDADES][IMPORTAR] Tiempo total: %.1f ms", ms_total)
    return resultado


def listar_localidades(
    db: Session,
    nombre: str | None,
    provincia: str | None,
    limit: int,
    offset: int,
) -> Response:
    t0 = time.perf_counter()
    clave = _clave_lista(nombre=nombre, provincia=provincia, limit=limit, offset=offset)
    cacheado = cache.obtener_cache_raw(clave)
    if cacheado is not None:
        ms = (time.perf_counter() - t0) * 1000
        logger.info(
            "[LOCALIDADES][CACHE HIT Redis] clave=%s | %.1f KB | %.2f ms",
            clave,
            len(cacheado.encode("utf-8")) / 1024,
            ms,
        )
        return _json_response(cacheado)

    t_db = time.perf_counter()
    resultado = localidad_service.listar_localidades(
        db=db,
        nombre=nombre,
        provincia=provincia,
        limit=limit,
        offset=offset,
    )
    respuesta = Paginado[LocalidadResponse].model_validate(resultado)
    contenido_json = respuesta.model_dump_json()
    ms_db = (time.perf_counter() - t_db) * 1000

    cache.guardar_cache_raw(clave, contenido_json, settings.cache_ttl_localidades)
    ms_total = (time.perf_counter() - t0) * 1000
    logger.info(
        "[LOCALIDADES][CACHE MISS DB->Redis] clave=%s | DB+JSON: %.2f ms | Total: %.2f ms | %.1f KB",
        clave,
        ms_db,
        ms_total,
        len(contenido_json.encode("utf-8")) / 1024,
    )
    return _json_response(contenido_json)


def listar_todas_localidades(
    db: Session,
    nombre: str | None,
    provincia: str | None,
) -> Response:
    t0 = time.perf_counter()
    clave = _clave_todas(nombre=nombre, provincia=provincia)
    cacheado = cache.obtener_cache_raw(clave)
    if cacheado is not None:
        ms = (time.perf_counter() - t0) * 1000
        logger.info(
            "[LOCALIDADES][CACHE HIT Redis] clave=%s | %.1f KB | %.2f ms",
            clave,
            len(cacheado.encode("utf-8")) / 1024,
            ms,
        )
        return _json_response(cacheado)

    t_db = time.perf_counter()
    localidades = localidad_service.listar_todas_localidades(
        db=db,
        nombre=nombre,
        provincia=provincia,
    )
    items = [LocalidadResponse.model_validate(loc) for loc in localidades]
    contenido_json = _LISTA_LOCALIDADES_ADAPTER.dump_json(items).decode("utf-8")
    ms_db = (time.perf_counter() - t_db) * 1000

    cache.guardar_cache_raw(clave, contenido_json, settings.cache_ttl_localidades)
    ms_total = (time.perf_counter() - t0) * 1000
    logger.info(
        "[LOCALIDADES][CACHE MISS DB->Redis] clave=%s | %d items | DB+JSON: %.2f ms | Total: %.2f ms | %.1f KB",
        clave,
        len(items),
        ms_db,
        ms_total,
        len(contenido_json.encode("utf-8")) / 1024,
    )
    return _json_response(contenido_json)


def obtener_localidad(db: Session, id_localidad: int) -> Response:
    t0 = time.perf_counter()
    clave = _clave_detalle(id_localidad)
    cacheado = cache.obtener_cache_raw(clave)
    if cacheado is not None:
        ms = (time.perf_counter() - t0) * 1000
        logger.info(
            "[LOCALIDADES][CACHE HIT Redis] clave=%s | %.2f ms",
            clave,
            ms,
        )
        return _json_response(cacheado)

    t_db = time.perf_counter()
    localidad = localidad_service.obtener_localidad(db=db, id_localidad=id_localidad)
    respuesta = LocalidadResponse.model_validate(localidad)
    contenido_json = respuesta.model_dump_json()
    ms_db = (time.perf_counter() - t_db) * 1000

    cache.guardar_cache_raw(clave, contenido_json, settings.cache_ttl_localidades)
    ms_total = (time.perf_counter() - t0) * 1000
    logger.info(
        "[LOCALIDADES][CACHE MISS DB->Redis] clave=%s | DB+JSON: %.2f ms | Total: %.2f ms",
        clave,
        ms_db,
        ms_total,
    )
    return _json_response(contenido_json)
