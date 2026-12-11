# Idea del proyecto: reservas de recursos compartidos

## El problema
En una organización hay recursos que usa todo el mundo y que no pertenecen a nadie: salas de reuniones, vehículos y equipos como proyectores o portátiles. Cuando se reservan por correo o de palabra, aparecen los solapes, nadie sabe qué está libre y no queda constancia de quién autorizó cada uso.

Quiero una aplicación web interna, pequeña, que resuelva eso: ver los recursos, saber cuándo están ocupados, pedir una reserva y que un responsable la apruebe.

## Usuarios
Hay dos tipos de usuario, y los dos entran con usuario y contraseña:

- **Trabajador**: consulta los recursos, pide reservas y gestiona las suyas.
- **Responsable**: hace lo mismo y, además, aprueba o rechaza las reservas pendientes.

No hay registro. Los usuarios y los recursos vienen cargados de inicio.

## Recursos
Todos los recursos tienen nombre, descripción, ubicación y un tipo. El tipo decide cómo se reservan:

| Tipo | Cómo se reserva |
|---|---|
| Sala | Por horas, en un día concreto: tramos de una hora entre las 08:00 y las 20:00. Una reserva puede ocupar varios tramos seguidos. |
| Vehículo | Por días completos. |
| Equipo | Por días completos. |

Un recurso puede estar inactivo. En ese caso no aparece ni se puede reservar.

## Qué se puede hacer

**1. Consultar los recursos.** Una única lista con todos los recursos activos, que se puede filtrar por tipo. De cada uno se ve el nombre, la descripción, la ubicación y el tipo.

**2. Consultar la ocupación.** Al elegir un recurso y una fecha, la aplicación muestra qué está libre: en una sala, cada tramo horario; en un vehículo o un equipo, el día. Las reservas pendientes de aprobar también ocupan.

**3. Reservar.** Se elige el recurso, la fecha y, en las salas, la hora de inicio y la de fin, y se indica el motivo. La aplicación debe impedir que dos reservas ocupen el mismo recurso a la vez, tanto si coinciden del todo como si se solapan en parte. No se puede reservar en el pasado ni con más de 30 días de antelación.

**4. Aprobar.** La reserva de un trabajador queda pendiente hasta que un responsable la resuelve: la aprueba, o la rechaza explicando el motivo, que el trabajador puede leer. Un responsable no resuelve sus propias reservas, porque las suyas nacen ya aprobadas.

**5. Cancelar.** Cada usuario ve sus reservas con su estado y puede cancelar las que aún no han empezado. Al cancelar, el recurso vuelve a quedar libre.

En todos los casos, cuando una operación no se puede hacer, la aplicación lo explica con un mensaje claro en español.

## Qué queda fuera

- **Tests automáticos**: se abordan en un trabajo posterior.

## Arquitectura
La aplicación es un monolito con dos partes, frontend y backend, y una base de datos. Las dos partes tienen la misma forma: capas que se llaman en una sola dirección, cada una solo a la siguiente.

**Backend: Python con FastAPI, SQLAlchemy y Pydantic**

| Capa | Para qué sirve |
|---|---|
| Controller | Traduce HTTP al dominio y de vuelta: rutas, validación de la forma de la petición y usuario actual. No contiene reglas de negocio. |
| Service | Las reglas de negocio: qué se puede reservar, quién puede aprobar y cuándo se puede cancelar. No sabe nada de HTTP: lanza errores del dominio. |
| Repository | Lee y guarda en la base de datos. Es la única capa que la conoce. |
| Modelo | Lo que comparten las capas: las entidades (la forma de las tablas), los DTO (la forma de la API), los enumerados y los errores del dominio. |

**Frontend: Angular**

| Capa | Para qué sirve |
|---|---|
| Presentación | Páginas y componentes: muestran el estado y recogen lo que hace el usuario. |
| Datos | Un servicio por funcionalidad. Es el único sitio que conoce la API. |
| Modelo | Los tipos que replican el contrato de la API y los enumerados con sus etiquetas. |

**Módulos.** El código se organiza por funcionalidad, con sus capas dentro, igual en las dos partes: `usuarios` (sesión y usuario actual), `recursos` (catálogo), `reservas` (ocupación, crear, consultar, aprobar, rechazar y cancelar) y `common` (lo que comparten los demás). Las dependencias van en una sola dirección: `reservas` usa `recursos` y `usuarios`, nunca al revés.

**Base de datos.** SQLite en un fichero local, sin instalación ni contenedores: las tablas se crean al arrancar y los datos iniciales se cargan con un script. Tres tablas: usuarios, recursos y reservas.

**Comunicación.** El frontend habla con el backend por HTTP con JSON. La sesión se mantiene con un token que se envía en cada petición. Todos los errores llegan con la misma forma (un código y un mensaje), y el frontend muestra el mensaje tal cual.

## Por qué esta tecnología
- **FastAPI**: API REST con validación y documentación interactiva sin configuración, útil para probar cada endpoint a mano.
- **Angular**: estructura clara de servicios y componentes, que encaja con la separación en capas.
- **SQLite**: cero montaje. Para un prototipo que se ejecuta en local es suficiente, a cambio de no controlar la concurrencia.

## Aclaraciones
Decisiones que concretan los apartados anteriores.

### Fechas y reservas
- **Reloj.** Las reglas se evalúan con el reloj del servidor en hora de Madrid. `creada_en` y `resuelta_en` se guardan en UTC.
- **Un solo día.** Una reserva es siempre de un único día, también en vehículos y equipos: tres días son tres reservas.
- **Salas.** Horas en punto, sin máximo de tramos y todos los días de la semana, sin festivos.
- **Cuándo empieza una reserva.** La de sala, a su hora de inicio. La de día completo, a las 08:00.
- **Ventana para reservar.** Se puede reservar para hoy mientras la reserva no haya empezado. El día 30 entra en el límite.
- **Horas según el tipo.** Una sala exige hora de inicio y de fin; un vehículo o un equipo no las admite. Se valida en el service.
- **Motivo.** Obligatorio, de 200 caracteres como máximo.
- **Límites por usuario.** No hay: ni número de reservas ni coincidencias entre recursos.

### Ocupación
- **Qué muestra.** Solo libre u ocupado, sin quién reservó ni el motivo, y sin distinguir pendiente de aprobada. En un vehículo o un equipo, un único libre u ocupado para el día.
- **Fechas admitidas.** Las mismas que al reservar: una fecha pasada o a más de 30 días da error de validación.
- **Hoy.** Lo que ya ha empezado se muestra como ocupado aunque no tenga reserva, de modo que libre significa siempre que se puede reservar.

### Aprobación y cancelación
- **Reservas del responsable.** Nacen aprobadas, con él mismo como `resuelta_por` y la hora de creación como `resuelta_en`.
- **Pendientes.** El responsable ve todas las pendientes de todos los usuarios, ordenadas por fecha de la reserva y hora de inicio. No ve el historial de los demás.
- **Rechazo.** El motivo es obligatorio al rechazar, de 200 caracteres como máximo.
- **Sin revocación.** Una reserva aprobada no se puede revocar.
- **Cancelación.** Solo cancela quien pidió la reserva, y solo si está pendiente o aprobada y no ha empezado. En cualquier otro caso, error. Un responsable no cancela las reservas de otros. No se guarda cuándo se canceló.
- **Pendiente sin resolver.** Si llega su inicio y nadie la ha resuelto, se queda pendiente, sin estado nuevo: ya no se puede resolver ni cancelar y deja de salirle al responsable. En las reservas del trabajador sigue como pendiente, sin opción de cancelar.
- **Operaciones que coinciden.** Si dos operaciones llegan sobre la misma reserva, gana la primera y la otra recibe el error de estado.

### Recursos
- **Tipo.** Hay un enumerado `TipoRecurso` (`SALA`, `VEHICULO`, `EQUIPO`), y la modalidad se deriva del tipo.
- **Datos propios de cada tipo.** `capacidad`, `matricula` y `numero_serie` son obligatorios según el tipo y solo informativos: se muestran con el recurso y no entran en ninguna regla.
- **Inactivos.** No hay forma de desactivar un recurso: los inactivos vienen así de inicio. Si tuviera reservas, seguirían apareciendo en las reservas de su solicitante.

### Sesión y errores
- **Token.** JWT de 8 horas, enviado en la cabecera `Authorization`, sin guardar nada en el servidor. El frontend lo guarda en `localStorage`, y cerrar sesión es borrarlo.
- **Contraseñas.** Hash con bcrypt.
- **Errores.** Todos con la misma forma y en español, incluidos los de validación (422). Los códigos se definen al diseñar cada endpoint.
- **Excepción al mensaje tal cual.** Si el backend no contesta, el frontend muestra un mensaje genérico propio.

### Arquitectura y entorno
- **Ocupación.** Su ruta cuelga de `/recursos`.
- **Entre módulos.** Un módulo usa a otro a través de su service, nunca de su repository.
- **Reglas en el service.** Todas las reglas de negocio están en el service y no repartidas, pensando en los tests posteriores.
- **Solapes y concurrencia.** El solape se comprueba en el service. No se garantiza ante peticiones simultáneas: es una limitación asumida.
- **Ejecución.** Dos procesos: uvicorn y el servidor de desarrollo de Angular con proxy. Python 3.10, Node 22 y la última versión estable de Angular.
- **Datos iniciales.** Dos responsables, tres trabajadores y treinta recursos, diez por tipo, con uno inactivo de cada tipo. Todos los usuarios tienen la misma contraseña. Se cargan seis reservas pendientes de trabajadores, con fechas relativas al día en que se lanza el script para que estén siempre en plazo. El script borra y recarga.

### Fuera del alcance
Además de los tests automáticos, quedan fuera editar reservas, las notificaciones y la administración de usuarios y recursos.
