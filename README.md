# TravelCoop

TravelCoop es una plataforma de viajes compartidos. Una persona publica un viaje y otras se suman para compartir el auto y, si quieren, también los gastos.

No es solo carpooling. Cada viaje funciona como un grupo: ahí se coordinan lugares y gastos. El hospedaje, las comidas y las actividades son opcionales.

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
