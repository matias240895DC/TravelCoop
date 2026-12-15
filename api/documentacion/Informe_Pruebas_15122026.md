# Informe de pruebas - TravelCoop

**Fecha:** 15/12/2026
**Responsable:** Lucrecia Yuzek (pruebas finales)
**Base del código:** rama `dev` en el commit `4f1e59b` (PR #33), más el arreglo de lugares libres del PR #34.
**Referencia:** documento `Correcciones_Roles_Viajes_Solicitudes_14122026`, secciones 10 y 11.

## Resumen

Se probaron todas las secciones del documento de correcciones: preparación del entorno, casos de borde (11.3), flujo completo con varios usuarios (sección 10) y filtros y paginación (11.1 y 11.2). **Todas las pruebas dieron el resultado esperado.**

Las pruebas se hicieron en Swagger y por consola con `curl`. Las secciones 10, 11.1 y 11.2 se hicieron sobre una **base limpia**, levantada desde cero.

## 1. Preparación del entorno

| Prueba | Resultado esperado | Resultado |
|---|---|---|
| `docker compose up -d --build` | db Healthy, migraciones Exited, app Started | OK |
| `alembic current` | `bbbed2d9565a (head)` | OK |
| `GET /api/localidades/importar` (admin) | 4037 localidades importadas | OK |

## 2. Casos de borde (sección 11.3)

### 2.1 Bloqueo y reactivación de usuarios

| Prueba | Esperado | Resultado |
|---|---|---|
| Admin desactiva un usuario | 200, `active: false` | OK |
| Usuario bloqueado hace login | 403 "Usuario bloqueado" | OK |
| Usuario bloqueado usa un token obtenido antes del bloqueo | 403 | OK |
| Admin intenta desactivarse a sí mismo | 400 | OK |
| Admin reactiva al usuario | 200, `active: true` | OK |
| Usuario reactivado hace login | 200 | OK |

### 2.2 Protección de los roles del sistema

| Prueba | Esperado | Resultado |
|---|---|---|
| Renombrar el rol `admin` | 400 | OK |
| Desactivar el rol `organizador` | 400 | OK |
| Crear un rol nuevo | 201 | OK |
| Editar el rol nuevo | 200 | OK |
| Desactivar el rol nuevo | 200 | OK |
| Reactivar el rol nuevo | 200 | OK |

### 2.3 Eliminación de vehículos

| Prueba | Esperado | Resultado |
|---|---|---|
| Borrar un vehículo sin viajes | 204 | OK |
| Borrar un vehículo con un viaje asociado | 409 | OK |
| Usuario común edita un vehículo ajeno | 403 | OK |
| Usuario común borra un vehículo ajeno | 403 | OK |
| Admin edita un vehículo ajeno | 200 | OK |
| Admin borra un vehículo ajeno | 204 | OK |

### 2.4 Límite de intentos (rate limit)

| Prueba | Esperado | Resultado |
|---|---|---|
| 7 intentos de login en menos de 1 minuto | 401 en los primeros 5, 429 desde el sexto | OK |
| 7 registros en menos de 1 minuto | 201 en los primeros 5, 429 desde el sexto | OK |
| Prueba de carga: 1000 pedidos de login, 50 en paralelo | 5 con 401 y 995 con 429, ningún error 500 | OK |

### 2.5 Cupo lleno

| Prueba | Esperado | Resultado |
|---|---|---|
| 4 pasajeros piden lugar en un viaje de 3 lugares | 201 cada uno | OK |
| El organizador acepta a 3 | 200 cada uno | OK |
| El organizador intenta aceptar al cuarto | 409 "No quedan cupos disponibles" | OK |
| Detalle del viaje | `lugares_libres: 0` | OK |

### 2.6 Levantar desde cero

| Prueba | Esperado | Resultado |
|---|---|---|
| `docker compose down -v` y `docker compose up --build -d` | Volumen nuevo, migraciones Exited, app Started | OK |
| `alembic current` | `bbbed2d9565a (head)` | OK |
| `python crear_admin.py` | Crea el usuario admin | OK |
| `GET /api/roles` | 1 admin, 2 organizador, 3 pasajero | OK |

## 3. Flujo completo con varios usuarios (sección 10)

Usuarios de prueba: Ana y Bruno (organizadores) y Ceci (pasajera).

| Paso | Esperado | Resultado |
|---|---|---|
| Registro de Ana, Bruno y Ceci | 201, sin rol en `integra_rol` | OK |
| Ana y Bruno crean vehículo y viaje | 201, rol organizador y fila en `pasajero_viaje` con `id_rol` 2 | OK |
| Ana intenta crear un segundo viaje | 409 (ya tiene un viaje activo) | OK |
| Ana intenta pedir lugar en el viaje de Bruno | 409 (ya tiene un viaje activo) | OK |
| Ceci pide lugar en los dos viajes | 201 y 201, dos pendientes en `/solicitudes/mias` | OK |
| Ana acepta a Ceci | 200, se borra la pendiente en el otro viaje y Ceci pasa a rol pasajero | OK |
| `/viajes/mis-viajes?rol=pasajero` de Ceci | Muestra el viaje de Ana | OK |
| Ceci pide lugar en el viaje de Bruno | 409 (ya tiene un viaje activo) | OK |
| Ceci se baja con `/salir` | 200, el viaje vuelve a tener 3 lugares libres | OK |
| Ceci vuelve a pedir lugar | 201, pendiente | OK |
| Ana rechaza a Ceci | 200, rechazada | OK |
| Ceci pide de nuevo | 409 | OK |
| Ana finaliza su viaje | 200, estado finalizado | OK |
| Bruno cancela su viaje | 200, estado cancelado | OK |
| Usuario común en `/admin/usuarios`, `/admin/solicitudes`, `/admin/viajes`, `/usuarios` y `/roles` | 403 en todas | OK |

## 4. Filtros y paginación (secciones 11.1 y 11.2)

| Ruta | Pruebas | Resultado |
|---|---|---|
| `GET /api/viajes/` | Sin filtros, por origen, por destino, por fecha, los tres combinados, fecha sin viajes y paginación con `limit` y `offset` | OK |
| `GET /api/viajes/todos` | Sin filtro y por estado (activo, finalizado, cancelado). Estado inválido: 422 | OK |
| `GET /api/viajes/mis-viajes` | Como organizador y como pasajero (solo solicitudes aceptadas) | OK |
| `GET /api/solicitudes/mias` | Sin filtro y por estado. Estado inválido: 422 | OK |
| `GET /api/viajes/{id}/solicitudes` | El organizador, con y sin estado. Otro usuario: 403 | OK |
| `GET /api/localidades/` | Sin tilde, con mayúsculas, con espacios, búsqueda parcial, sin resultados y filtro por provincia | OK |
| `GET /api/usuarios` | Por nombre (sin distinguir mayúsculas), por email y por `active` | OK |
| `GET /api/roles` | Por nombre y por `active` | OK |
| `GET /api/admin/solicitudes` | Sin filtro, por estado y por viaje | OK |
| `GET /api/admin/viajes` | Sin filtro y por `active` | OK |

## 5. Observaciones

1. **Lugares libres en 0 (corregido en el PR #34).** Las rutas `GET /api/admin/viajes`, crear, editar, cancelar y finalizar viaje devolvían `lugares_libres: 0` aunque el viaje tuviera lugares. El PR #34 lo corrige. Este informe se hizo con ese arreglo aplicado.
2. **Id de los roles en bases anteriores.** En una base creada antes del PR #33, los roles tienen otros id y queda el rol viejo `usuario`. No afecta el funcionamiento, porque el código busca los roles por nombre. En una base limpia los id son 1, 2 y 3.
3. **Viajes pasados sin finalizar (pendiente de decisión del grupo).** Si el organizador no finaliza un viaje cuya fecha ya pasó, el viaje sigue activo. El organizador y sus pasajeros quedan sin poder crear ni pedir otro viaje.
4. **Mensaje del 409 al volver a pedir lugar después de un rechazo (sugerencia).** Hoy dice "Ya tenés una solicitud o participación registrada en este viaje". Sería más claro "Tu solicitud fue rechazada en este viaje".