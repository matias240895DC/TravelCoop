# TravelCoop

TravelCoop es una plataforma de viajes compartidos. Una persona publica un viaje y otras se suman para compartir el auto y, si quieren, también los gastos.

No es solo carpooling. Cada viaje funciona como un grupo: ahí se coordinan lugares y gastos. El hospedaje, las comidas y las actividades son opcionales.

## Carpetas

El servidor y la pantalla van en carpetas distintas, para que no se mezclen.

```text
TravelCoop
├── README.md            esta guía, Docker, la forma de trabajar y Git
├── .gitignore           qué no se sube, para api y para frontend
└── api
    ├── main.py            arranca la API, conecta el router maestro, slowapi y GZip
    ├── crear_admin.py     crea el usuario administrador usando los datos del .env
    ├── routers            el maestro incluye cada router. Cada router llama a su controller
    ├── controllers        reciben el pedido, llaman a services y arman la respuesta
    ├── services           la lógica de negocio y consultas a la base
    ├── schemas            los esquemas Pydantic de entrada y salida
    ├── alembic            migraciones versionadas de la base de datos
    ├── config
    │   ├── settings.py    variables de entorno leídas con Pydantic BaseSettings
    │   ├── bd             conexión y modelos SQLAlchemy
    │   └── helpers        seguridad JWT, paginado, rate limit, Georef y caché Redis
    ├── documentacion      SRS, diagrama de clases e informes de pruebas
    ├── Dockerfile
    ├── docker-compose.yml levanta PostgreSQL, Redis, migraciones+admin y la API
    ├── docker.md          guía rápida de Docker dentro de api
    ├── .env               claves de tu máquina, no se sube
    ├── .env.example       plantilla de esas claves, sí se sube
    ├── requirements.txt
    └── .venv              Python de tu máquina, no se sube
```

- `api/` es el servidor, la base de datos y Docker. Lo que ya está armado vive ahí.
- `frontend/` va a ser la pantalla. Esa carpeta se crea cuando empiece esa parte, al lado de `api/`.

Los comandos de Git se corren en la raíz, donde está este archivo. Los de Python y Docker se corren dentro de `api/`.

## Cómo se trabaja en la API

La API se trabaja con MVC. Cada carpeta llama a la siguiente, siempre en este orden.

MVC quiere decir Model, View, Controller:

| Letra | Nombre | En este proyecto |
| --- | --- | --- |
| M | Model | El esquema de los datos. Vive en `schemas` |
| V | View | Lo que ve la persona. La pantalla va a estar en `frontend`. Mientras tanto, la API devuelve datos y Swagger muestra las rutas |
| C | Controller | Recibe el pedido y arma la respuesta. Vive en `controllers` |

`routers` es la puerta de las direcciones. `services` es la lógica. El controller llama a `services`, y el service llama a `schemas`.

El pedido recorre esta relación, siempre en este orden:

```text
main.py
   llama al router maestro
router maestro
   incluye cada router
routers
   llama al controller
controllers
   llama al service
services
   llama al schema
```

El ejemplo de abajo usa la pieza `ejemplo`, para que no se mezcle con una tarea real como viajes o usuarios. Cuando se arme una tarea de verdad, se cambia `ejemplo` por el nombre de esa pieza.

```text
main.py                 llama a routers.master
routers.master          incluye routers.ejemplo
routers.ejemplo         llama a controllers.ejemplo
controllers.ejemplo     llama a services.ejemplo
services.ejemplo        llama a schemas.ejemplo
```

1. `main.py` arranca el servidor y llama solo al router maestro.
2. `routers.master` incluye cada router que se vaya creando. Cuando aparece un router nuevo, se suma en el maestro.
3. `routers.ejemplo` define las direcciones. Cada función del router llama a una función de `controllers.ejemplo`.
4. `controllers.ejemplo` recibe el pedido, llama a `services.ejemplo` y devuelve la respuesta.
5. `services.ejemplo` tiene la lógica. Cuando necesita el dato, llama a `schemas.ejemplo`.
6. `schemas.ejemplo` es el Model: la forma de los datos que entran y los que salen.

`config/bd` guarda la conexión y la configuración de la base. `config/helpers` guarda funciones de apoyo y optimización. El service puede usar esas dos carpetas cuando la tarea lo necesita.

### Ejemplo de cómo se llama cada archivo

Este ejemplo muestra la forma. Usa el nombre `ejemplo`. No es una tarea de TravelCoop: cuando se arme viajes, usuario u otra pieza, se copia esta forma y se cambia el nombre.

El prefijo sale de `API_PREFIX` en el `.env`. Se pone una sola vez, en `main.py`, cuando se conecta el router maestro. El valor de hoy es `/api`.

El maestro y cada router declaran sus direcciones sin repetir ese prefijo. El controller tampoco lo agrega. Si el maestro o un router pone `/api` y `main.py` también lo pone al conectarlo, la dirección queda `/api/api/ejemplos`.

Los nombres de archivo usan guion bajo, no un punto en el medio. `router_master.py` se puede importar. `router.master.py` no, porque Python lee ese punto como otra carpeta.

#### En `main.py`

`main.py` lee el prefijo del `.env` y conecta solo el router maestro.

```python
import os

from fastapi import FastAPI
from routers import router_master

api_prefix = os.environ.get("API_PREFIX", "/api")

app = FastAPI(title="TravelCoop")

app.include_router(router_master.router, prefix=api_prefix)
```

`include_router` conecta el `router` de `routers/router_master.py` y le agrega el prefijo. `main.py` no incluye uno por uno los routers de viajes, usuarios u otra pieza. Eso lo hace el maestro.

#### En `routers.master`

Archivo: `routers/router_master.py`. Junta todos los routers. No pone `/api`.

```python
from fastapi import APIRouter

from routers import router_ejemplo

router = APIRouter()

router.include_router(router_ejemplo.router)
```

Cuando se crea otro router, se suma en este archivo:

```python
from fastapi import APIRouter

from routers import router_ejemplo, router_otra_pieza

router = APIRouter()

router.include_router(router_ejemplo.router)
router.include_router(router_otra_pieza.router)
```

#### En `routers.ejemplo`

Archivo: `routers/router_ejemplo.py`. Cada función declara una dirección y llama al controller. Este archivo no vuelve a poner `/api`.

```python
from fastapi import APIRouter

from controllers import ejemplo as ejemplo_controller
from schemas.ejemplo import Ejemplo, EjemploCreate, EjemploFiltros, EjemplosPaginados

router = APIRouter(tags=["Ejemplo"])


@router.get("/ejemplos", summary="Listar ejemplos", response_model=EjemplosPaginados)
def listar_ejemplos(filtros: EjemploFiltros) -> EjemplosPaginados:
    return ejemplo_controller.listar_ejemplos(filtros)


@router.get("/ejemplos/{id}", summary="Obtener un ejemplo", response_model=Ejemplo)
def ver_ejemplo(id: int) -> Ejemplo:
    return ejemplo_controller.ver_ejemplo(id)


@router.post("/ejemplos", summary="Crear un ejemplo", response_model=Ejemplo, status_code=201)
def crear_ejemplo(ejemplo: EjemploCreate) -> Ejemplo:
    return ejemplo_controller.crear_ejemplo(ejemplo)
```

`main.py` agrega el prefijo al conectar el maestro. Las direcciones quedan `/api/ejemplos` y `/api/ejemplos/{id}`.

`listar_ejemplos` del router llama a `ejemplo_controller.listar_ejemplos`. El router no resuelve la lógica y no habla con la base.

#### En `controllers.ejemplo`

Archivo: `controllers/ejemplo.py`. El router llama a esta función. El controller llama al service y devuelve lo que el service resolvió. Acá no se agrega `/api`.

```python
from schemas.ejemplo import Ejemplo, EjemploCreate, EjemploFiltros, EjemplosPaginados
from services import ejemplo as ejemplo_service


def listar_ejemplos(filtros: EjemploFiltros) -> EjemplosPaginados:
    return ejemplo_service.listar_ejemplos(filtros)


def ver_ejemplo(id: int) -> Ejemplo:
    return ejemplo_service.ver_ejemplo(id)


def crear_ejemplo(ejemplo: EjemploCreate) -> Ejemplo:
    return ejemplo_service.crear_ejemplo(ejemplo)
```

La llamada queda así: el router ejecuta `ejemplo_controller.listar_ejemplos(filtros)`, y esa función del controller ejecuta `ejemplo_service.listar_ejemplos(filtros)`.

#### En `services.ejemplo`

Archivo: `services/ejemplo.py`. El controller llama a esta función. Acá está la lógica. El service usa el schema para la forma de los datos.

```python
from schemas.ejemplo import Ejemplo, EjemploCreate, EjemploFiltros, EjemplosPaginados


def listar_ejemplos(filtros: EjemploFiltros) -> EjemplosPaginados:
    # Acá va la lógica de la lista.
    # El resultado se arma con el schema EjemplosPaginados.
    return EjemplosPaginados(items=[], total=0)


def ver_ejemplo(id: int) -> Ejemplo:
    # Acá se busca el ejemplo por id.
    return Ejemplo(id=id, nombre="")


def crear_ejemplo(ejemplo: EjemploCreate) -> Ejemplo:
    # Acá se valida y se guarda.
    return Ejemplo(id=1, nombre=ejemplo.nombre)
```

La llamada queda así: el controller ejecuta `ejemplo_service.listar_ejemplos(filtros)`, y el service usa `schemas.ejemplo` para devolver los datos con la forma acordada.

#### En `schemas.ejemplo`

Archivo: `schemas/ejemplo.py`. El service llama a estos esquemas. Acá se define qué datos tiene un ejemplo.

```python
from pydantic import BaseModel


class EjemploCreate(BaseModel):
    nombre: str


class Ejemplo(BaseModel):
    id: int
    nombre: str


class EjemploFiltros(BaseModel):
    nombre: str | None = None


class EjemplosPaginados(BaseModel):
    items: list[Ejemplo]
    total: int
```

El recorrido de listar ejemplos, de punta a punta:

```text
main.py llama a routers.master
routers.master incluye routers.ejemplo
routers.ejemplo, en listar_ejemplos, llama a controllers.ejemplo
controllers.ejemplo, en listar_ejemplos, llama a services.ejemplo
services.ejemplo, en listar_ejemplos, usa schemas.ejemplo
```

### Nombres de los archivos

Cada pieza usa el mismo nombre en todas las carpetas. Si la pieza es el viaje, el nombre es `viaje`.

El nombre para hablar del archivo es la carpeta, un punto y la pieza:

| Nombre | Archivo en el disco | Qué contiene |
| --- | --- | --- |
| `routers.master` | `routers/router_master.py` | Incluye cada router. `main.py` llama solo a este |
| `routers.viaje` | `routers/router_viaje.py` | Las direcciones. Llama a `controllers.viaje` |
| `controllers.viaje` | `controllers/viaje.py` | Las funciones que usa el router. Llama a `services.viaje` |
| `services.viaje` | `services/viaje.py` | La lógica de los viajes. Llama a `schemas.viaje` |
| `schemas.viaje` | `schemas/viaje.py` | El esquema del viaje, el Model |
| `bd.viaje` | `config/bd/viaje.py` | Lo que el viaje lee o guarda en la base |
| `helpers.viaje` | `config/helpers/viaje.py` | Funciones de apoyo de los viajes |

En Python, el punto del nombre significa carpeta. Por eso `controllers.viaje` es el archivo `viaje.py` adentro de `controllers`. El `.py` es la extensión. El archivo no se llama `controllers.viaje.py`, porque ese punto le impediría a Python importarlo como `controllers.viaje`.

Otra pieza repite la misma regla. Usuario queda así:

- `routers/router_usuario.py`, que se nombra `routers.usuario`
- `controllers/usuario.py`, que se nombra `controllers.usuario`
- `services/usuario.py`, que se nombra `services.usuario`

En una tarea real se usa el mismo orden. `main.py` llama a `routers.master`. `routers.master` incluye `routers.viaje`. `routers.viaje` llama a `controllers.viaje`. `controllers.viaje` llama a `services.viaje`. `services.viaje` llama a `schemas.viaje`. El ejemplo de código de más arriba usa `ejemplo` para no ocupar esos nombres.

### Dónde va cada tarea

Cuando te toca una tarea, creás los archivos de esa pieza en cada capa. Si la tarea es "buscar viajes":

| Archivo | Qué se hace ahí |
| --- | --- |
| `routers/router_viaje.py` | La dirección para buscar viajes. Llama al controller |
| `controllers/viaje.py` | Recibir la búsqueda y llamar a `services.viaje` |
| `services/viaje.py` | Filtrar por origen, destino y fecha. Llama a `schemas.viaje` |
| `schemas/viaje.py` | La forma de los datos del viaje |
| `config/bd/viaje.py` | La consulta a la base, si esa búsqueda la necesita |
| `config/helpers/viaje.py` | Una función que esa búsqueda comparte con otra parte |

Una persona puede tener una sola tarea y crear varios archivos, porque la misma tarea pasa por el router, el controller y el service. Todo eso va en archivos, no adentro de `main.py`.

### Qué está implementado en la API

La API ya implementa todas las capas MVC (`routers`, `controllers`, `services`, `schemas`, `config`) conectadas desde `routers/router_master.py` con el prefijo `API_PREFIX` (`/api`):

| Módulo | Rutas principales | Detalle |
| --- | --- | --- |
| **Health** | `GET /api/health` | Verifica que la API responda (`{"estado": "ok"}`) |
| **Auth** | `POST /api/auth/registro`, `POST /api/auth/login` | Contraseñas con `bcrypt`, tokens JWT y rate limit (`5/minute` con `slowapi`). El usuario se registra sin rol fijo |
| **Localidades** | `GET /api/localidades/`, `/todas`, `/{id}`, `/importar` *(admin)* | Importa las 4.037 localidades de Argentina desde la API Georef, filtra sin distinguir tildes y usa **caché en Redis** con precarga automática al importar |
| **Vehículos** | `POST/GET/PATCH/DELETE /api/vehiculos/` | CRUD de vehículos del usuario (el admin puede ver y gestionar todos) |
| **Viajes** | `POST/GET/PATCH /api/viajes/`, `/todos`, `/mis-viajes`, `/{id}`, `/cancelar`, `/finalizar`, `/salir` | Regla de un único viaje activo por usuario, finalización manual, bajada del pasajero, lugares libres calculados y respuestas enriquecidas con localidades, vehículo y organizador |
| **Solicitudes** | `POST /api/viajes/{id}/solicitudes`, `GET /api/viajes/{id}/solicitudes`, `GET /api/solicitudes/mias`, `PATCH /api/solicitudes/{id}/aceptar\|rechazar` | Bloqueo de fila con `FOR UPDATE` al aceptar para evitar sobreventa, asignación dinámica de rol `pasajero` al aceptar y limpieza automática de otras solicitudes pendientes |
| **Calificaciones** | `POST/GET /api/viajes/{id}/calificaciones`, `GET /api/viajes/{id}/participantes`, `GET /api/usuarios/{id}/calificaciones` | Calificaciones (1 a 5 + comentario) entre compañeros de viajes finalizados, sin duplicados y con promedio de reputación |
| **Admin, Usuarios y Roles** | `GET /api/admin/*`, CRUD `/api/usuarios/*`, CRUD `/api/roles/*` | Rutas protegidas con `require_admin`. Los 3 roles base (`admin`, `organizador`, `pasajero`) se precargan por migración de Alembic y el usuario `admin` se crea automáticamente desde `docker-compose.yml` con `crear_admin.py` |

## Cómo arrancar Docker y el proyecto

Docker levanta el mismo Python y la misma base en cada computadora. Nadie instala PostgreSQL a mano.

Hacé estos pasos la primera vez. Después, para trabajar, alcanza con abrir Docker y encender los contenedores.

### 1. Descargar Docker

Entrá a [Docker Desktop](https://www.docker.com/products/docker-desktop/) y bajá el instalador de tu sistema.

### 2. Instalarlo según tu sistema

#### Windows

1. Abrí el instalador.
2. Dejá **Per-user installation**. Instala Docker para tu usuario.
3. Dejá el motor **WSL 2**. Las imágenes de este proyecto, Python y PostgreSQL, son de Linux, y WSL 2 las corre.
4. El acceso directo del escritorio puede quedar marcado.
5. Terminá la instalación. Si pide reiniciar, reiniciá la computadora.

En Windows, Docker necesita la plataforma de máquina virtual y WSL actualizado. Si Docker Desktop no arranca, abrí PowerShell como administrador y corré, en este orden:

```powershell
wsl --install
```

Instala WSL si todavía no está. Si Windows dice que ya está instalado, seguí con el siguiente.

```powershell
Enable-WindowsOptionalFeature -Online -FeatureName VirtualMachinePlatform
```

Activa la plataforma de máquina virtual. Sin eso, WSL 2 y Docker no pueden correr. Cuando pregunte si querés reiniciar, respondé que sí. Tiene que reiniciar la computadora.

```powershell
wsl --update
```

Actualiza WSL. Docker pide una versión reciente. Este comando se puede repetir cuando Docker avise que WSL está viejo.

```powershell
wsl --status
wsl -l -v
```

`wsl --status` muestra si WSL está listo. `wsl -l -v` lista las distribuciones. Cuando Docker ya arrancó, tiene que aparecer `docker-desktop` en estado `Running` y versión `2`.

Al volver del reinicio, abrí **Docker Desktop** desde el menú Inicio y esperá a que diga que está corriendo. La primera vez puede tardar varios minutos.

#### macOS

1. Abrí el archivo `.dmg`.
2. Arrastrá Docker a la carpeta Aplicaciones.
3. Abrí Docker desde Aplicaciones y aceptá el acuerdo.
4. Esperá a que el ícono de la barra superior muestre que Docker está corriendo.

En Mac no hace falta WSL ni los comandos de Windows de más arriba.

Si el procesador es Apple y Docker pide Rosetta, se instala con:

```bash
softwareupdate --install-rosetta
```

#### Linux

1. Bajá el paquete de tu distribución desde la página de Docker Desktop: Ubuntu, Debian o Fedora.
2. Instalalo con el instalador de paquetes de tu sistema.
3. Abrí Docker Desktop y esperá a que esté corriendo.

Linux necesita virtualización KVM activada. En una computadora con escritorio, Docker Desktop es el camino de este proyecto. Si ya tenés Docker Engine, alcanza con que estos dos comandos muestren una versión:

```bash
docker --version
docker compose version
```

### 3. Comprobar que Docker responde

Abrí una terminal nueva y corré:

```bash
docker --version
docker compose version
```

Los dos tienen que mostrar un número. Si la terminal dice que no reconoce `docker`, Docker Desktop no está abierto, o la terminal se abrió antes de instalarlo. Cerrala, abrí otra y repetí.

### 4. Preparar la carpeta `api`

Parate en `api`:

```bash
cd api
```

Si todavía no tenés `.env`, copiá la plantilla.

En Windows:

```powershell
copy .env.example .env
```

En macOS y Linux:

```bash
cp .env.example .env
```

Abrí `.env` y configurá tus valores locales (el `.env` no se sube a GitHub):

- `POSTGRES_PASSWORD`: clave propia para PostgreSQL.
- `JWT_SECRET`: clave secreta larga para firmar los tokens JWT (obligatoria).
- `ADMIN_EMAIL` y `ADMIN_PASSWORD`: credenciales del usuario administrador que se crea automáticamente al levantar Docker.
- `REDIS_HOST` y `REDIS_PORT`: ya traen valores por defecto (`redis` y `6379`).

Creá el entorno de Python de tu máquina.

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

Instalá las librerías:

```bash
pip install -r requirements.txt
```

### 5. Encender el proyecto

Con Docker Desktop abierto, y parado en `api`:

```bash
docker compose up --build -d
```

Qué hace cada parte:

- `docker compose` lee `docker-compose.yml` y levanta todo el stack en orden: PostgreSQL (`db`), Redis (`redis`), `migraciones` (`alembic upgrade head && python crear_admin.py`) y la API (`app`).
- `up` crea los contenedores, si todavía no existen, y los arranca.
- `--build` arma otra vez la imagen de la aplicación. La primera vez descarga Python e instala `requirements.txt`.
- `-d` deja los contenedores corriendo y te devuelve la terminal.

La primera vez tarda. Al terminar, mirá el estado:

```bash
docker compose ps
```

Tienen que aparecer tres contenedores en ejecución:

- `api-app-1` en ejecución, con el puerto `8000`
- `api-db-1` en ejecución y `healthy`, con el puerto `5432`
- `api-redis-1` en ejecución y `healthy`, con el puerto `6379`

(`api-migraciones-1` ejecuta las migraciones de Alembic + `crear_admin.py` y se detiene con código `0` antes de que arranque `app`.)

`healthy` quiere decir que PostgreSQL y Redis ya aceptan conexiones.

### 6. Comprobar que responde y cargar localidades

La API se abre en el navegador:

```text
http://localhost:8000/api/docs
```

Ahí está Swagger.

1. Probá `GET /api/health`: tiene que devolver `{"estado": "ok"}`.
2. Iniciá sesión como administrador en `POST /api/auth/login` con el `ADMIN_EMAIL` y `ADMIN_PASSWORD` de tu `.env`, copiá el `access_token` y pegalo en el botón **Authorize** de Swagger.
3. Corré una sola vez `GET /api/localidades/importar`: descarga las 4.037 localidades de Argentina desde la API Georef, las guarda en PostgreSQL y precarga automáticamente el snapshot en Redis.
4. Probá `GET /api/localidades/todas` o `GET /api/localidades/?provincia=misiones` para confirmar que responde desde la caché de Redis.

El puerto `5432` es PostgreSQL y el `6379` es Redis. El navegador no muestra una página en esos puertos. Para ver la base, entrá con este comando, parado en `api`:

```bash
docker compose exec db psql -U travelcoop -d travelcoop
```

El prompt pasa a `travelcoop=#`. Ahí:

```text
\conninfo
\dt
\q
```

- `\conninfo` muestra a qué base estás conectado.
- `\dt` lista las tablas creadas por las migraciones de Alembic.
- `\q` sale de la base y vuelve a la terminal.

Desde tu computadora, PostgreSQL está en `localhost:5432` y Redis en `localhost:6379`. Adentro de Docker, la aplicación llega a ellos por sus nombres de servicio (`db` y `redis`). `localhost` dentro del contenedor es el propio contenedor.

### Comandos de todos los días

| Comando | Para qué sirve |
| --- | --- |
| `docker compose up --build -d` | Enciende todo el stack y reconstruye la imagen si cambió `Dockerfile` o `requirements.txt` |
| `docker compose up -d` | Enciende todo el stack sin reconstruir |
| `docker compose ps` | Muestra el estado de `app`, `db` y `redis` |
| `docker compose logs -f app` | Muestra los logs de la API en tiempo real (incluidos tiempos de caché Redis) |
| `docker compose logs migraciones` | Muestra las migraciones aplicadas y el resultado de `crear_admin.py` |
| `docker compose logs db` | Muestra lo que imprimió PostgreSQL |
| `docker compose exec app python crear_admin.py` | Crea o verifica manualmente el usuario administrador |
| `docker compose exec redis redis-cli KEYS "localidades:*"` | Lista las claves guardadas en caché de Redis |
| `docker compose exec redis redis-cli FLUSHDB` | Vacía la caché de Redis manualmente |
| `docker compose exec db psql -U travelcoop -d travelcoop` | Entra a PostgreSQL por consola |
| `docker compose down` | Apaga los contenedores. Los datos de la base quedan guardados |
| `docker compose down -v` | Apaga los contenedores y borra también los datos de la base (útil para probar desde cero) |
| `ruff check .` | Verifica que no haya errores de estilo en todo el código (con `.venv` activo en `api/`) |

Si editás un archivo de Python, el contenedor ve el cambio porque la carpeta `api` está compartida con el contenedor. Si el programa ya estaba corriendo, reiniciá la aplicación para que tome el cambio:

```bash
docker compose restart app
```

Si cambiaste `requirements.txt` o el `Dockerfile`, volvé a encender con `--build`.

## Cómo funciona

Quien organiza un viaje carga estos datos:

- desde dónde sale
- hacia dónde va
- qué día viaja
- cuántos lugares tiene libres
- cuánto estima que cuesta compartir los gastos

Quien quiere viajar busca por origen, destino y fecha, pide un lugar y coordina con el organizador.

### Ejemplo

Alguien viaja de Posadas a Buenos Aires y tiene 4 lugares en el auto. Publica el viaje. Otras personas que van al mismo destino piden un lugar y se reparten combustible y peajes. Si el grupo quiere, también organiza el hospedaje, las comidas o alguna actividad. Nada de eso es obligatorio.

## Primera versión

La primera versión incluye solo esto:

1. **Registro e inicio de sesión.** Crear una cuenta y entrar.
2. **Crear y publicar viajes.** Cargar origen, destino, fecha, lugares y costo estimado.
3. **Buscar viajes.** Filtrar por origen, destino y fecha.
4. **Pedir un lugar.** Solicitar sumarse a un viaje publicado.
5. **Chat.** El organizador y los participantes se escriben dentro del viaje.
6. **Gastos compartidos.** Ver cuánto le tocaría pagar a cada persona.
7. **Perfil y valoración.** Ver el perfil de una persona y dejar una valoración después del viaje.

## Más adelante

Cuando la primera versión funcione, se pueden sumar:

- hospedaje y actividades
- mapas
- verificación de identidad
- reservas
- viajes a eventos o destinos turísticos

## Las partes del sistema

Estas son las piezas con las que vamos a trabajar. Sirve para hablar todos de lo mismo.

| Pieza | Qué es |
| --- | --- |
| Usuario | La persona que se registra |
| Viaje | El recorrido que alguien publica |
| Solicitud | El pedido de un lugar en ese viaje |
| Chat | La conversación entre el organizador y los participantes |
| Gasto | El cálculo de lo que se comparte |
| Valoración | La opinión sobre otro usuario después del viaje |

Hay dos roles:

- **Organizador.** Crea el viaje y decide quién se suma.
- **Participante.** Busca un viaje y pide un lugar.

## Cómo trabajamos con Git

Estos comandos se escriben en la raíz de `TravelCoop`, no adentro de `api/`. Desde ahí Git ve las dos partes del proyecto.

`main` queda para producción. Nadie programa directo ahí.

De `main` sale `dev`. `dev` es la rama del equipo: ahí se junta el trabajo de todos.

De `dev` sale tu rama. Ahí trabajás vos, en una sola cosa.

Cuando terminás, tu rama vuelve a `dev`. Cuando `dev` está listo para publicarse, pasa a `main`.

```text
main          producción. No se programa acá.
 └── dev      acá se junta el trabajo del equipo
      ├── feature/buscar_viajes_04122026
      └── fix/corregir_error_cliente_04122026
```

### Cómo se llama una rama

El nombre va en minúscula, con guion bajo, sin espacios, y con la fecha del día. La fecha se escribe día, mes y año, todo junto: `04122026` es el 4 de diciembre de 2026.

- Función nueva: `feature/descripcion_corta_DDMMAAAA`
- Corrección de un error: `fix/descripcion_corta_DDMMAAAA`

Ejemplos:

```bash
git checkout -b feature/buscar_viajes_04122026
git checkout -b fix/corregir_error_cliente_04122026
```

Una rama, un tema. Si la rama es el buscador, no corrijas otra cosa ahí.

### Crear `dev` la primera vez

Esto lo hace una sola persona. El resto no lo repite.

```bash
git checkout main
git pull origin main
git checkout -b dev
git push -u origin dev
```

Después, cada compañero baja esa rama:

```bash
git checkout main
git pull origin main
git checkout dev
```

### Antes de empezar a trabajar

Siempre creá tu rama desde `dev` recién actualizado. Si no, arrancás con código viejo y después aparecen conflictos.

```bash
git checkout dev
git pull origin dev
git checkout -b feature/buscar_viajes_04122026
```

Cambiá el nombre por el de tu tarea. Si estás corrigiendo un error, el nombre empieza con `fix/`.

`git checkout -b` hace dos cosas: crea la rama y te pasa a ella. Sin el `-b`, Git solo te mueve a una rama que ya existe.

### Pasarte de una rama a otra

Para ver en qué rama estás:

```bash
git branch
```

La que tiene `*` es la actual.

Para entrar a una rama que ya existe:

```bash
git checkout dev
```

Antes de cambiar, guardá tu trabajo con un commit. Si cambiás de rama con archivos a medio hacer, Git a veces no te deja, o se lleva esos cambios a la otra rama.

### Guardar y subir tu trabajo

```bash
git status
git add .
git commit -m "Agregar la búsqueda de viajes por fecha"
git push -u origin feature/buscar_viajes_04122026
```

Qué hace cada comando:

1. `git status` muestra qué archivos cambiaste. Leé esa lista antes de seguir.
2. `git add .` prepara esos cambios para guardarlos.
3. `git commit` los guarda en tu rama. El mensaje dice qué hiciste, en una frase.
4. `git push -u origin ...` sube la rama a GitHub. El `-u` se usa solo la primera vez. Después alcanza con `git push`.

### Traer los cambios de los demás

Hacelo al empezar el día y otra vez antes de mezclar tu rama en `dev`.

```bash
git checkout dev
git pull origin dev
git checkout feature/buscar_viajes_04122026
git merge dev
```

El último comando copia dentro de tu rama lo último que ya está en `dev`. Si Git no dice nada de conflictos, seguí trabajando.

### Si tu rama salió de `dev` y `dev` avanzó mucho

Pasa seguido. Creaste tu rama desde `dev` y el trabajo lo hiciste ahí, en la tuya. Mientras tanto, otros compañeros mezclaron su trabajo en `dev`. Tu rama quedó vieja: sigue con el `dev` del día en que la creaste.

En `dev` no se trabaja. No se edita ningún archivo y no se hace ningún commit. Solo se entra para actualizarla con `git pull` y enseguida se sale, de vuelta a la rama que creaste.

No abras otra rama. No copies archivos a mano. No borres la tuya. El trabajo sigue en esa rama vieja. Lo único que hacés es traerle el `dev` nuevo.

1. Parate en la rama que creaste. `git branch` muestra el nombre: la que tiene `*` es esa. Si `git status` muestra cambios sin guardar, el commit va en tu rama, antes de salir.

```bash
git branch
git status
git add .
git commit -m "Guardar el avance antes de traer dev"
```

2. Entrá a `dev` solo para actualizarla. No cambies archivos ahí.

```bash
git checkout dev
git pull origin dev
```

3. Salí de `dev` enseguida. Volvé a la rama que creaste, la que quedó vieja. En el comando va el nombre de esa rama, el que te mostró `git branch`. No dejes escrito `dev`.

Si tu rama se llama `fix/corregir_error_cliente_04122026`, el comando queda así:

```bash
git checkout fix/corregir_error_cliente_04122026
git merge dev
```

`git merge dev` se corre parado en tu rama. Copia lo nuevo de `dev` adentro de la tuya. `dev` no se toca.

4. Si Git no nombra conflictos, seguí trabajando en tu rama. No vuelvas a programar en `dev`.
5. Si nombra conflictos, resolvelos en tu rama, de a un archivo, como está explicado más abajo. Si no sabés qué código dejar, preguntale a quien hizo ese cambio.
6. Subí tu rama, no `dev`:

```bash
git push
```

El nombre de tu rama no cambia. Tus commits no se pierden: el merge les suma lo nuevo de `dev`.

Hacé esto en cuanto notes que `dev` se movió, y otra vez antes de abrir el pull request. Si esperás muchos días, se cruzan más líneas y aparecen más conflictos.

### Si aparece un conflicto

Un conflicto aparece cuando vos y otra persona cambiaron las mismas líneas. Git no elige solo. Deja las dos versiones marcadas en el archivo.

El archivo queda así:

```text
<<<<<<< HEAD
tu código
=======
el código que vino de dev
>>>>>>> dev
```

- Lo que está entre `<<<<<<< HEAD` y `=======` es lo tuyo.
- Lo que está entre `=======` y `>>>>>>> dev` es lo que vino de `dev`.
- Esas tres líneas son marcas de Git. No tienen que quedar en el código.

Para resolverlo:

1. Abrí el archivo que Git te nombró.
2. Dejá el código que tiene que quedar. Puede ser el tuyo, el otro, o los dos combinados.
3. Borrá las líneas que empiezan con `<<<<<<<`, `=======` y `>>>>>>>`.
4. Guardá el archivo.
5. Avisale a Git que ya está resuelto:

```bash
git add nombre_del_archivo
git commit -m "Resolver conflicto en nombre_del_archivo"
```

Si hay varios archivos en conflicto, repetí el `git add` con cada uno y hacé un solo commit al final.

Si no sabés qué versión dejar, no borres el trabajo de la otra persona. Preguntale a quien tocó ese archivo y lo resuelven juntos.

En el editor, arriba del conflicto aparecen botones para quedarte con tu cambio, con el que vino, o con los dos. Después igual revisá que no hayan quedado marcas, guardá, y seguí con `git add` y `git commit`.

### Cuando terminaste

1. Traé otra vez lo último de `dev` y resolvé los conflictos si aparecen.
2. Subí tu rama con `git push`.
3. En GitHub, abrí un pull request de tu rama hacia `dev`.
4. Un compañero lo revisa.
5. Se mezcla en `dev`.

No mezcles tu rama directo en `main`. `main` solo se actualiza desde `dev`, cuando esa versión ya está lista.

### Reglas

- No hagas commits en `main`.
- No hagas commits en `dev`. Tu trabajo va en una rama `feature/...` o `fix/...`.
- Antes de crear tu rama, actualizá `dev`.
- Si `dev` avanzó mientras vos seguías en tu rama, no crees otra. Traé `dev` a la rama que ya tenés.
- Una rama por tarea.
- Si `git status` muestra archivos que no reconocés, preguntá antes de subirlos.
- No subas `.env`, `.venv` ni, cuando exista el frontend, `node_modules`. El `.gitignore` de la raíz ya los deja afuera.
