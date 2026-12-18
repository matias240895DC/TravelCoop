import logging
import time
from decimal import Decimal
from typing import Any
from urllib.error import URLError

from fastapi import HTTPException, status
from sqlalchemy import func, insert, select
from sqlalchemy.orm import Session

from config.bd.models import Localidad
from config.helpers import cache, georef
from config.helpers.paginado import paginar
from schemas.localidad import ImportacionLocalidades

logger = logging.getLogger("uvicorn")

PAIS = "Argentina"
PREFIJO_CACHE_LOCALIDADES = "localidades:"

# PostgreSQL acepta hasta 65535 valores por consulta; cada localidad usa 7.
TAMANIO_TANDA = 1000

ACENTOS_ORIGEN = "áéíóúü"
ACENTOS_DESTINO = "aeiouu"
_TABLA_SIN_TILDES = str.maketrans(ACENTOS_ORIGEN, ACENTOS_DESTINO)


def normalizar_texto_busqueda(texto: str | None) -> str:
    """Normaliza a minúsculas y sin tildes (usado en consultas SQL y claves de caché)."""
    if not texto:
        return ""
    return texto.strip().lower().translate(_TABLA_SIN_TILDES)


def _sin_tildes(texto: str) -> str:
    return normalizar_texto_busqueda(texto)


def _columna_sin_tildes(columna: Any) -> Any:
    return func.translate(func.lower(columna), ACENTOS_ORIGEN, ACENTOS_DESTINO)


def _coordenada(valor: float | None) -> Decimal | None:
    if valor is None:
        return None
    return Decimal(str(round(valor, 6)))


def _a_fila(dato: dict[str, Any]) -> dict[str, Any]:
    centroide = dato.get("centroide") or {}
    localidad_censal = dato.get("localidad_censal") or {}
    provincia = dato.get("provincia") or {}
    return {
        "id_georef": dato["id"],
        "nombre": dato["nombre"],
        "ciudad": localidad_censal.get("nombre") or dato["nombre"],
        "provincia": provincia.get("nombre"),
        "pais": PAIS,
        "latitud": _coordenada(centroide.get("lat")),
        "longitud": _coordenada(centroide.get("lon")),
    }


def importar_localidades(db: Session) -> ImportacionLocalidades:
    """Trae las localidades de la API Georef y las guarda. Solo se puede hacer una vez."""
    ya_importadas = db.scalar(
        select(func.count(Localidad.id)).where(Localidad.id_georef.is_not(None))
    )
    if ya_importadas:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f"Las localidades ya están cargadas ({ya_importadas} registros).",
        )

    t_georef = time.perf_counter()
    try:
        datos = georef.obtener_localidades()
    except (URLError, TimeoutError, ValueError, KeyError) as error:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="No se pudo obtener las localidades de la API del gobierno",
        ) from error
    ms_georef = (time.perf_counter() - t_georef) * 1000

    filas = list({fila["id_georef"]: fila for fila in map(_a_fila, datos)}.values())

    t_db = time.perf_counter()
    for i in range(0, len(filas), TAMANIO_TANDA):
        db.execute(insert(Localidad).values(filas[i : i + TAMANIO_TANDA]))
    db.commit()
    ms_db = (time.perf_counter() - t_db) * 1000
    cache.invalidar_prefijo(PREFIJO_CACHE_LOCALIDADES)

    logger.info(
        "[LOCALIDADES][IMPORTAR] Georef: %.1f ms | PostgreSQL INSERT (%d filas): %.1f ms",
        ms_georef,
        len(filas),
        ms_db,
    )

    return ImportacionLocalidades(importadas=len(filas))


def _consulta_localidades(
    nombre: str | None,
    provincia: str | None,
) -> Any:
    consulta = select(Localidad).order_by(Localidad.provincia, Localidad.nombre)
    if nombre:
        consulta = consulta.where(
            _columna_sin_tildes(Localidad.nombre).like(f"%{_sin_tildes(nombre)}%")
        )
    if provincia:
        consulta = consulta.where(
            _columna_sin_tildes(Localidad.provincia).like(
                f"%{_sin_tildes(provincia)}%"
            )
        )
    return consulta


def listar_localidades(
    db: Session,
    nombre: str | None,
    provincia: str | None,
    limit: int,
    offset: int,
) -> dict[str, Any]:
    consulta = _consulta_localidades(nombre=nombre, provincia=provincia)
    return paginar(db, consulta, limit=limit, offset=offset)


def listar_todas_localidades(
    db: Session,
    nombre: str | None,
    provincia: str | None,
) -> list[Localidad]:
    """Devuelve todas las localidades coincidentes sin paginar (ideal para combos/selects)."""
    consulta = _consulta_localidades(nombre=nombre, provincia=provincia)
    return list(db.scalars(consulta).all())


def obtener_localidad(db: Session, id_localidad: int) -> Localidad:
    localidad = db.get(Localidad, id_localidad)
    if not localidad:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"La localidad con ID {id_localidad} no existe.",
        )
    return localidad
