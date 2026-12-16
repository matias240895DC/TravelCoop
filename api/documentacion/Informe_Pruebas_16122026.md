# Informe de pruebas - 16/12/2026

Responsable: Lucrecia Yuzek
Rama probada: dev, commit 3b36045 (incluye Redis y el módulo de calificaciones)
Herramientas: Docker Compose, Swagger (/api/docs) y curl desde la terminal (WSL Ubuntu)

## 1. Instalación en limpio

Se clonó el repositorio en una carpeta nueva, se creó el .env a partir de .env.example y se levantó con:

```bash
docker compose -p prueba up -d --build
docker compose -p prueba ps -a
```

| Verificación | Esperado | Obtenido | Estado |
|---|---|---|---|
| Existe .env.example | Sí | Sí | OK |
| Contenedor db | healthy | healthy | OK |
| Contenedor redis | healthy | healthy | OK |
| Contenedor migraciones | Exited (0) | Exited (0) | OK |
| Contenedor app estable | Up sin reinicios | Up en dos mediciones seguidas | OK |
| Swagger | Carga en /api/docs | Carga | OK |
| Login del admin en instalación nueva | 200 | 401 hasta correr crear_admin.py, después 200 | Observación 1 |

## 2. Seguridad y permisos

| Prueba | Ruta | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| Admin con token | GET /api/admin/usuarios | 200 | 200, lista con el admin y rol admin | OK |
| Sin token | GET /api/admin/usuarios | 401 | 401 "Token faltante o inválido" | OK |
| Usuario común con token | GET /api/admin/usuarios | 403 | 403 "Se necesita rol de administrador" | OK |

## 3. Validaciones

| Prueba | Ruta | Esperado | Obtenido | Estado |
|---|---|---|---|---|
| Registro válido | POST /api/auth/registro | 201 | 201 | OK |
| Contraseña de 6 caracteres | POST /api/auth/registro | 422 | 422 string_too_short (mínimo 8) | OK |
| Falta el campo dni | POST /api/auth/registro | 422 | 422 missing dni | OK |
| Email ya registrado | POST /api/auth/registro | 409 | 409 | OK |
| Contraseña incorrecta | POST /api/auth/login | 401 sin revelar si el email existe | 401 "Email o contraseña incorrectos" | OK |

## 4. Límite de intentos (rate limiting)

Se enviaron 15 pedidos seguidos desde la terminal con curl. Ejemplo para el login:

```bash
for i in $(seq 1 15); do echo -n "Intento $i: "; curl -s -o /dev/null -w "%{http_code}\n" -X POST http://localhost:8000/api/auth/login -H "Content-Type: application/json" -d '{"email":"usuario@prueba.com","password":"equivocada"}'; done
```

| Ruta | Intentos 1 a 5 | Intentos 6 a 15 | Estado |
|---|---|---|---|
| POST /api/auth/login | 401 | 429 | OK |
| POST /api/auth/registro | 409 | 429 | OK |

Límite comprobado: 5 intentos. Cumple el requisito del SRS para /login y /registro.

## 5. Calidad de código

| Verificación | Esperado | Obtenido | Estado |
|---|---|---|---|
| ruff check . | Sin errores | Sin errores | OK |

## 6. Observaciones y mejoras

1. El usuario admin no se crea en una instalación nueva. Las migraciones crean las tablas, pero los roles y el admin los carga crear_admin.py, que no se ejecuta solo. Propuesta: que el servicio migraciones ejecute `sh -c "alembic upgrade head && python crear_admin.py"`, o documentar en el README el comando `docker compose exec app python crear_admin.py`.
2. El README (sección 5) dice que aparecen dos contenedores. Ahora son cuatro: db, redis, migraciones y app. Conviene indicar `docker compose ps -a` para ver también migraciones.
3. En Swagger, las respuestas 401, 403 y 429 figuran como Undocumented. Mejora menor de documentación.
4. Los errores 422 devuelven en el campo "input" la contraseña enviada (comportamiento por defecto de Pydantic). Mejora menor de seguridad.

## 7. No incluido en esta prueba

- Módulo de calificaciones (PR #36).
- Rutas de viajes y solicitudes.