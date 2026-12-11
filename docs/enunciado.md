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

**Módulos.** El código se organiza por funcionalidad, con sus capas dentro, igual en las dos partes: `usuarios` (sesión y usuario actual), `recursos` (catálogo y ocupación), `reservas` (crear, consultar, aprobar, rechazar y cancelar) y `common` (lo que comparten los demás). Las dependencias van en una sola dirección: `reservas` usa `recursos` y `usuarios`, nunca al revés.

**Base de datos.** SQLite en un fichero local, sin instalación ni contenedores: las tablas se crean al arrancar y los datos iniciales se cargan con un script. Tres tablas: usuarios, recursos y reservas.

**Comunicación.** El frontend habla con el backend por HTTP con JSON. La sesión se mantiene con un token que se envía en cada petición. Todos los errores llegan con la misma forma (un código y un mensaje), y el frontend muestra el mensaje tal cual.

## Por qué esta tecnología
- **FastAPI**: API REST con validación y documentación interactiva sin configuración, útil para probar cada endpoint a mano.
- **Angular**: estructura clara de servicios y componentes, que encaja con la separación en capas.
- **SQLite**: cero montaje. Para un prototipo que se ejecuta en local es suficiente, a cambio de no controlar la concurrencia.
