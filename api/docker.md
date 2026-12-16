# Docker en TravelCoop

Estos archivos viven en la carpeta `api`. Todos los comandos de esta guía se corren desde ahí.

Docker levanta el mismo Python y la misma base de datos en la computadora de cada programador. Nadie instala PostgreSQL a mano.

La guía completa, con la instalación en Windows, macOS y Linux, está en el `README.md` de la raíz.

## Archivos

| Archivo | Para qué sirve | ¿Se sube a GitHub? |
| --- | --- | --- |
| `Dockerfile` | Receta de la imagen de la aplicación | Sí |
| `docker-compose.yml` | Enciende la aplicación y la base juntos | Sí |
| `requirements.txt` | Lista de librerías de Python | Sí |
| `.env.example` | Nombres de las variables, sin claves reales | Sí |
| `.env` | Valores de tu computadora, incluida la clave de la base | No |
| `.dockerignore` | Lo que no se copia dentro de la imagen | Sí |
| `.venv` | Entorno de Python de tu computadora | No |

## Primera vez

1. Instalá [Docker Desktop](https://www.docker.com/products/docker-desktop/) y dejalo abierto. Tiene que decir que está corriendo. En Windows, si no arranca, seguí los comandos de WSL del `README.md`.
2. Parate en la carpeta `api`. Si todavía no tenés `.env`:

En Windows:

```powershell
copy .env.example .env
```

En macOS y Linux:

```bash
cp .env.example .env
```

3. Creá el entorno de Python de tu máquina y activalo.

En Windows:

```powershell
python -m venv .venv
.venv\Scripts\activate
```

En macOS y Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

4. Instalá las librerías:

```bash
pip install -r requirements.txt
```

5. Encendé los contenedores:

```bash
docker compose up --build -d
```

La primera vez descarga Python y PostgreSQL. Puede tardar.

6. Comprobá el estado:

```bash
docker compose ps
```

`api-app-1` tiene que estar en ejecución. `api-db-1` y `api-redis-1` tienen que estar en ejecución y `healthy`. (`api-migraciones-1` corre `alembic upgrade head && python crear_admin.py` y se apaga al terminar.)

7. Abrí Swagger:

```text
http://localhost:8000/api/docs
```

Logueate como admin en `POST /api/auth/login` (con `ADMIN_EMAIL` y `ADMIN_PASSWORD` de tu `.env`) y corré una sola vez `GET /api/localidades/importar` para cargar las localidades y precargar Redis.

## Comandos

| Comando | Para qué sirve |
| --- | --- |
| `docker compose up --build -d` | Enciende y reconstruye la imagen |
| `docker compose up -d` | Enciende sin reconstruir |
| `docker compose ps` | Muestra si `app`, `db` y `redis` están corriendo |
| `docker compose logs -f app` | Muestra los logs de la aplicación en tiempo real |
| `docker compose logs migraciones` | Muestra las migraciones y el resultado de `crear_admin.py` |
| `docker compose exec app python crear_admin.py` | Crea o verifica manualmente el usuario admin |
| `docker compose exec redis redis-cli KEYS "localidades:*"` | Lista las claves en caché de Redis |
| `docker compose exec redis redis-cli FLUSHDB` | Limpia la caché de Redis |
| `docker compose down` | Apaga los contenedores. La base queda guardada |
| `docker compose down -v` | Apaga y borra también los datos de la base |
| `docker compose exec db psql -U travelcoop -d travelcoop` | Entra a la base |

## Dónde está cada cosa

- La API se abre en el puerto `APP_PORT` del `.env` (8000), en `http://localhost:8000/api/docs`.
- PostgreSQL, desde tu computadora, está en `localhost` y el puerto `POSTGRES_PORT` (5432). Redis está en `localhost:6379`.
- Dentro de Docker, la aplicación llega a PostgreSQL por el nombre `db` y a Redis por el nombre `redis`. `localhost` dentro del contenedor es el propio contenedor.
