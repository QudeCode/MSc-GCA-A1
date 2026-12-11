# Requisitos funcionales

Salen de [enunciado.md](enunciado.md), incluido su apartado Aclaraciones. T = Trabajador, R = Responsable.

| ID | Requisito | Rol |
|---|---|---|
| RF-01 | Iniciar sesión con usuario y contraseña. | T, R |
| RF-02 | Ver el usuario conectado y su rol, y cerrar sesión. | T, R |
| RF-03 | Consultar una lista única con todos los recursos activos, con su nombre, descripción, ubicación, tipo y el dato propio del tipo (capacidad, matrícula o número de serie). | T, R |
| RF-04 | Filtrar la lista de recursos por tipo. | T, R |
| RF-05 | Consultar la ocupación de un recurso en una fecha reservable (de hoy a 30 días): libre u ocupado por tramo horario en una sala, y para el día en un vehículo o un equipo; lo reservado, pendiente o aprobado, y lo ya empezado salen como ocupados. | T, R |
| RF-06 | Reservar una sala indicando fecha, hora de inicio y hora de fin en punto entre las 08:00 y las 20:00, y motivo (obligatorio, hasta 200 caracteres). | T, R |
| RF-07 | Reservar un vehículo o un equipo para un día completo indicando fecha y motivo (obligatorio, hasta 200 caracteres). | T, R |
| RF-08 | Al reservar, impedir que la reserva coincida del todo o en parte con otra pendiente o aprobada del mismo recurso. | T, R |
| RF-09 | Al reservar, impedir hacerlo en el pasado, para algo que ya ha empezado o con más de 30 días de antelación. | T, R |
| RF-10 | Al reservar, impedir hacerlo sobre un recurso inactivo. | T, R |
| RF-11 | Que la reserva de un trabajador quede pendiente de aprobación. | T |
| RF-12 | Que la reserva de un responsable nazca aprobada, resuelta por él mismo. | R |
| RF-13 | Consultar las reservas pendientes de todos los usuarios que aún no han empezado, ordenadas por fecha y hora de inicio. | R |
| RF-14 | Aprobar una reserva pendiente que aún no ha empezado. | R |
| RF-15 | Rechazar una reserva pendiente que aún no ha empezado, indicando el motivo (obligatorio, hasta 200 caracteres). | R |
| RF-16 | Consultar las reservas propias con su estado y, si fue rechazada, el motivo del rechazo. | T, R |
| RF-17 | Cancelar una reserva propia pendiente o aprobada que aún no ha empezado, dejando libre el recurso. | T, R |
| RF-18 | Recibir un mensaje claro en español cuando una operación no se puede hacer, y uno genérico cuando el servidor no contesta. | T, R |
