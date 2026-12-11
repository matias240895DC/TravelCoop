import json
from typing import Any
from urllib.parse import urlencode
from urllib.request import urlopen

# API de normalización de datos geográficos del gobierno argentino.
URL_LOCALIDADES = "https://apis.datos.gob.ar/georef/api/localidades"

# La API devuelve como máximo 5000 resultados por pedido.
MAXIMO_POR_PEDIDO = 5000

CAMPOS = (
    "id,nombre,provincia.nombre,localidad_censal.nombre,centroide.lat,centroide.lon"
)

# La API puede tardar más de 30 segundos en responder la lista completa.
TIEMPO_ESPERA_SEGUNDOS = 120


def obtener_localidades() -> list[dict[str, Any]]:
    """Trae todas las localidades de Argentina desde la API Georef, pidiendo de a tandas."""
    localidades: list[dict[str, Any]] = []
    inicio = 0
    while True:
        parametros = urlencode(
            {"max": MAXIMO_POR_PEDIDO, "inicio": inicio, "campos": CAMPOS}
        )
        with urlopen(
            f"{URL_LOCALIDADES}?{parametros}", timeout=TIEMPO_ESPERA_SEGUNDOS
        ) as respuesta:
            datos = json.load(respuesta)

        localidades.extend(datos["localidades"])
        inicio += datos["cantidad"]
        if datos["cantidad"] == 0 or inicio >= datos["total"]:
            return localidades
