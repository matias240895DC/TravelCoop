import uvicorn
from fastapi import FastAPI, Request, Response
from fastapi.middleware.gzip import GZipMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded

from config.helpers.limiter import limiter
from config.settings import settings
from routers import router_master

# Prefijo común de la API. Swagger y las rutas quedan debajo de este camino.
api_prefix = settings.api_prefix
# Adentro del contenedor la API escucha en el 8000.
# APP_PORT del .env es el puerto con el que se abre desde la computadora.
app_port = 8000

app = FastAPI(
    title="TravelCoop",
    docs_url=f"{api_prefix}/docs",
    redoc_url=f"{api_prefix}/redoc",
    openapi_url=f"{api_prefix}/openapi.json",
    swagger_ui_parameters={"syntaxHighlight": False},
)


# Starlette pide un handler que reciba cualquier Exception; el de slowapi solo acepta RateLimitExceeded.
def limite_superado(request: Request, exc: Exception) -> Response:
    if not isinstance(exc, RateLimitExceeded):
        raise exc
    return _rate_limit_exceeded_handler(request, exc)


app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, limite_superado)
app.add_middleware(GZipMiddleware, minimum_size=1000)

app.include_router(router_master.router, prefix=api_prefix)


if __name__ == "__main__":
    # Esto va antes de uvicorn.run: ese llamado arranca el servidor y no pasa a la línea siguiente.
    print("TravelCoop iniciado")
    print("Entorno:", settings.app_env)
    print("Swagger:", f"http://localhost:{settings.app_port}{api_prefix}/docs")
    recarga = settings.app_env == "development"
    uvicorn.run("main:app", host="0.0.0.0", port=app_port, reload=recarga)
