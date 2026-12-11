import calendar
from collections import defaultdict
from datetime import date, datetime, time, timedelta

from app.common import service as common_service
from app.recursos import service as recursos_service
from app.recursos.model import Modalidad, Recurso
from app.reservas import repository
from app.reservas.model import (
    ESTADOS_VIVOS,
    CrearReservaDTO,
    DiaOcupacionDTO,
    EstadoReserva,
    FechaFueraDePlazo,
    HoraNoEnPunto,
    HorarioFueraDeRango,
    HorasInvertidas,
    HorasNoAdmitidas,
    HorasObligatorias,
    MotivoDemasiadoLargo,
    MotivoObligatorio,
    MotivoRechazoDemasiadoLargo,
    MotivoRechazoObligatorio,
    OcupacionDTO,
    OcupacionMesDTO,
    PendienteDTO,
    RecursoOcupado,
    Reserva,
    ReservaAjena,
    ReservaDTO,
    ReservaEmpezada,
    ReservaNoCancelable,
    ReservaNoEncontrada,
    ReservaNoPendiente,
    ReservaPropia,
    ReservaYaEmpezada,
    TramoDTO,
)
from app.usuarios import service as usuarios_service
from app.usuarios.model import Rol, Usuario

# Las salas se reservan en tramos de una hora entre estas horas.
HORA_APERTURA = 8
HORA_CIERRE = 20

# Una reserva de día completo empieza a esta hora.
INICIO_DIA_COMPLETO = time(8)

# Se puede reservar, y consultar la ocupación, de hoy a hoy + este número de días.
DIAS_DE_ANTELACION = 30

MAX_CARACTERES_MOTIVO = 200


# --- Crear -----------------------------------------------------------------


def crear_reserva(datos: CrearReservaDTO, solicitante: Usuario) -> ReservaDTO:
    """Crea la reserva si cumple todas las reglas; si no, lanza el error de la primera que falla.

    La de un trabajador queda pendiente. La de un responsable nace aprobada,
    resuelta por él mismo en el momento de crearla.
    """
    ahora = common_service.ahora()

    motivo = _comprobar_motivo(datos.motivo)
    recurso = recursos_service.obtener_activo(datos.recurso_id)
    _comprobar_plazo(datos.fecha, ahora.date())
    _comprobar_horas(recurso, datos.hora_inicio, datos.hora_fin)
    if _ha_empezado(datos.fecha, datos.hora_inicio or INICIO_DIA_COMPLETO, ahora):
        raise ReservaYaEmpezada()

    # El solape no está garantizado ante peticiones simultáneas: limitación asumida.
    vivas = repository.listar_vivas(recurso.id, datos.fecha)
    if any(_se_solapan(viva, datos.hora_inicio, datos.hora_fin) for viva in vivas):
        raise RecursoOcupado()

    creada_en = common_service.a_utc(ahora)
    es_responsable = solicitante.rol is Rol.RESPONSABLE
    reserva = repository.guardar(
        Reserva(
            recurso_id=recurso.id,
            solicitante_id=solicitante.id,
            fecha=datos.fecha,
            hora_inicio=datos.hora_inicio,
            hora_fin=datos.hora_fin,
            motivo=motivo,
            estado=EstadoReserva.APROBADA if es_responsable else EstadoReserva.PENDIENTE,
            resuelta_por_id=solicitante.id if es_responsable else None,
            resuelta_en=creada_en if es_responsable else None,
            creada_en=creada_en,
        )
    )
    return _a_dto(reserva, recurso, ahora)


def _comprobar_motivo(motivo: str) -> str:
    """Devuelve el motivo sin espacios a los lados, o lanza el error que toque."""
    motivo = motivo.strip()
    if not motivo:
        raise MotivoObligatorio()
    if len(motivo) > MAX_CARACTERES_MOTIVO:
        raise MotivoDemasiadoLargo(MAX_CARACTERES_MOTIVO)
    return motivo


def _comprobar_horas(recurso: Recurso, inicio: time | None, fin: time | None) -> None:
    if recurso.modalidad is not Modalidad.POR_HORAS:
        if inicio is not None or fin is not None:
            raise HorasNoAdmitidas()
        return

    if inicio is None or fin is None:
        raise HorasObligatorias()
    if not _en_punto(inicio) or not _en_punto(fin):
        raise HoraNoEnPunto()
    if inicio < time(HORA_APERTURA) or fin > time(HORA_CIERRE):
        raise HorarioFueraDeRango(HORA_APERTURA, HORA_CIERRE)
    if fin <= inicio:
        raise HorasInvertidas()


def _en_punto(hora: time) -> bool:
    return hora.minute == 0 and hora.second == 0 and hora.microsecond == 0


# --- Consultar las propias -------------------------------------------------


def listar_mias(usuario: Usuario) -> list[ReservaDTO]:
    """Las reservas del usuario, de la más reciente a la más antigua, con su recurso."""
    ahora = common_service.ahora()
    reservas = repository.listar_de_solicitante(usuario.id)
    recursos = recursos_service.obtener_por_ids({reserva.recurso_id for reserva in reservas})
    return [_a_dto(reserva, recursos[reserva.recurso_id], ahora) for reserva in reservas]


def _a_dto(reserva: Reserva, recurso: Recurso, ahora: datetime) -> ReservaDTO:
    return ReservaDTO(
        id=reserva.id,
        recurso_id=recurso.id,
        recurso_nombre=recurso.nombre,
        recurso_tipo=recurso.tipo,
        fecha=reserva.fecha,
        hora_inicio=reserva.hora_inicio,
        hora_fin=reserva.hora_fin,
        motivo=reserva.motivo,
        estado=reserva.estado,
        motivo_rechazo=reserva.motivo_rechazo,
        creada_en=reserva.creada_en,
        se_puede_cancelar=_se_puede_cancelar(reserva, ahora),
    )


def _se_puede_cancelar(reserva: Reserva, ahora: datetime) -> bool:
    """Pendiente o aprobada y sin empezar. Quién puede cancelarla lo decide quien cancela."""
    return reserva.estado in ESTADOS_VIVOS and not _reserva_empezada(reserva, ahora)


def _reserva_empezada(reserva: Reserva, ahora: datetime) -> bool:
    return _ha_empezado(reserva.fecha, reserva.hora_inicio or INICIO_DIA_COMPLETO, ahora)


def _dto_actualizado(id_reserva: int, ahora: datetime) -> ReservaDTO:
    """La reserva tal como ha quedado tras cambiarla, con su recurso (aunque esté inactivo)."""
    reserva = repository.buscar_por_id(id_reserva)
    recurso = recursos_service.obtener_por_ids({reserva.recurso_id})[reserva.recurso_id]
    return _a_dto(reserva, recurso, ahora)


# --- Pendientes, aprobar y rechazar (solo responsables) --------------------
# Que el usuario sea responsable lo exige el controller con exigir_responsable.


def listar_pendientes() -> list[PendienteDTO]:
    """Las pendientes de todos los usuarios que aún no han empezado, por fecha y hora.

    Una pendiente cuyo inicio llega sin resolver sigue pendiente, pero deja de salir aquí.
    """
    ahora = common_service.ahora()
    reservas = [
        reserva
        for reserva in repository.listar_pendientes_desde(ahora.date())
        if not _reserva_empezada(reserva, ahora)
    ]
    recursos = recursos_service.obtener_por_ids({reserva.recurso_id for reserva in reservas})
    solicitantes = usuarios_service.obtener_por_ids(
        {reserva.solicitante_id for reserva in reservas}
    )
    return [
        PendienteDTO(
            **_a_dto(reserva, recursos[reserva.recurso_id], ahora).model_dump(),
            solicitante_id=reserva.solicitante_id,
            solicitante_nombre=solicitantes[reserva.solicitante_id].nombre,
        )
        for reserva in reservas
    ]


def aprobar(id_reserva: int, responsable: Usuario) -> ReservaDTO:
    ahora = common_service.ahora()
    _comprobar_resoluble(id_reserva, responsable, ahora)
    resuelta = repository.cambiar_estado(
        id_reserva,
        (EstadoReserva.PENDIENTE,),
        EstadoReserva.APROBADA,
        resuelta_por_id=responsable.id,
        resuelta_en=common_service.a_utc(ahora),
    )
    if not resuelta:
        # Otra operación la ha resuelto o cancelado entre la comprobación y el cambio.
        raise ReservaNoPendiente()
    return _dto_actualizado(id_reserva, ahora)


def rechazar(id_reserva: int, motivo: str, responsable: Usuario) -> ReservaDTO:
    ahora = common_service.ahora()
    motivo = _comprobar_motivo_rechazo(motivo)
    _comprobar_resoluble(id_reserva, responsable, ahora)
    resuelta = repository.cambiar_estado(
        id_reserva,
        (EstadoReserva.PENDIENTE,),
        EstadoReserva.RECHAZADA,
        resuelta_por_id=responsable.id,
        resuelta_en=common_service.a_utc(ahora),
        motivo_rechazo=motivo,
    )
    if not resuelta:
        raise ReservaNoPendiente()
    return _dto_actualizado(id_reserva, ahora)


def _comprobar_resoluble(id_reserva: int, responsable: Usuario, ahora: datetime) -> None:
    """Existe, está pendiente, no es del propio responsable y no ha empezado."""
    reserva = repository.buscar_por_id(id_reserva)
    if reserva is None:
        raise ReservaNoEncontrada()
    if reserva.estado is not EstadoReserva.PENDIENTE:
        raise ReservaNoPendiente()
    if reserva.solicitante_id == responsable.id:
        raise ReservaPropia()
    if _reserva_empezada(reserva, ahora):
        raise ReservaEmpezada("aprobar ni rechazar")


def _comprobar_motivo_rechazo(motivo: str) -> str:
    """Devuelve el motivo sin espacios a los lados, o lanza el error que toque."""
    motivo = motivo.strip()
    if not motivo:
        raise MotivoRechazoObligatorio()
    if len(motivo) > MAX_CARACTERES_MOTIVO:
        raise MotivoRechazoDemasiadoLargo(MAX_CARACTERES_MOTIVO)
    return motivo


# --- Cancelar --------------------------------------------------------------


def cancelar(id_reserva: int, usuario: Usuario) -> ReservaDTO:
    """Solo quien la pidió, solo si está pendiente o aprobada y no ha empezado.

    Un responsable tampoco cancela las de otros. No se guarda cuándo se canceló.
    """
    ahora = common_service.ahora()
    reserva = repository.buscar_por_id(id_reserva)
    if reserva is None:
        raise ReservaNoEncontrada()
    if reserva.solicitante_id != usuario.id:
        raise ReservaAjena()
    if reserva.estado not in ESTADOS_VIVOS:
        raise ReservaNoCancelable()
    if _reserva_empezada(reserva, ahora):
        raise ReservaEmpezada("cancelar")
    if not repository.cambiar_estado(id_reserva, ESTADOS_VIVOS, EstadoReserva.CANCELADA):
        raise ReservaNoCancelable()
    return _dto_actualizado(id_reserva, ahora)


# --- Ocupación -------------------------------------------------------------


def consultar_ocupacion(id_recurso: int, fecha: date) -> OcupacionDTO:
    """La ocupación de un recurso activo en una fecha del plazo admitido.

    Un tramo está ocupado si lo pisa una reserva viva, del todo o en parte, o
    si ya ha empezado. Así, libre significa siempre que se puede reservar.
    """
    ahora = common_service.ahora()
    _comprobar_plazo(fecha, ahora.date())
    recurso = recursos_service.obtener_activo(id_recurso)
    reservas = repository.listar_vivas(id_recurso, fecha)
    tramos = _tramos_del_dia(recurso, fecha, reservas, ahora)
    return OcupacionDTO(fecha=fecha, modalidad=recurso.modalidad, tramos=tramos)


def consultar_ocupacion_mes(id_recurso: int, anio: int, mes: int) -> OcupacionMesDTO:
    """Para cada día del mes dentro del plazo, si está ocupado del todo.

    Un día está ocupado si no le queda ningún tramo libre: en una sala, los
    doce; en un vehículo o un equipo, el único. Usa las mismas reglas que la
    ocupación de un día. Si ningún día del mes está en plazo, FechaFueraDePlazo.
    """
    ahora = common_service.ahora()
    hoy = ahora.date()
    primero = date(anio, mes, 1)
    ultimo = date(anio, mes, calendar.monthrange(anio, mes)[1])
    desde = max(primero, hoy)
    hasta = min(ultimo, hoy + timedelta(days=DIAS_DE_ANTELACION))
    if desde > hasta:
        raise FechaFueraDePlazo()

    recurso = recursos_service.obtener_activo(id_recurso)
    reservas_por_dia: dict[date, list[Reserva]] = defaultdict(list)
    for reserva in repository.listar_vivas_entre(id_recurso, desde, hasta):
        reservas_por_dia[reserva.fecha].append(reserva)

    dias = []
    fecha = desde
    while fecha <= hasta:
        tramos = _tramos_del_dia(recurso, fecha, reservas_por_dia[fecha], ahora)
        dias.append(DiaOcupacionDTO(fecha=fecha, ocupado=not any(t.libre for t in tramos)))
        fecha += timedelta(days=1)

    return OcupacionMesDTO(mes=f"{anio:04d}-{mes:02d}", modalidad=recurso.modalidad, dias=dias)


def _tramos_del_dia(
    recurso: Recurso, fecha: date, reservas: list[Reserva], ahora: datetime
) -> list[TramoDTO]:
    """Los tramos de un día con las reservas vivas de ese día."""
    if recurso.modalidad is Modalidad.POR_HORAS:
        return [
            _tramo_de_sala(fecha, time(hora), time(hora + 1), reservas, ahora)
            for hora in range(HORA_APERTURA, HORA_CIERRE)
        ]
    return [_tramo_de_dia_completo(fecha, reservas, ahora)]


def _tramo_de_sala(
    fecha: date, inicio: time, fin: time, reservas: list[Reserva], ahora: datetime
) -> TramoDTO:
    ocupado = _ha_empezado(fecha, inicio, ahora) or any(
        _se_solapan(reserva, inicio, fin) for reserva in reservas
    )
    return TramoDTO(hora_inicio=inicio, hora_fin=fin, libre=not ocupado)


def _tramo_de_dia_completo(fecha: date, reservas: list[Reserva], ahora: datetime) -> TramoDTO:
    # Cualquier reserva viva del día ocupa el día entero.
    ocupado = _ha_empezado(fecha, INICIO_DIA_COMPLETO, ahora) or bool(reservas)
    return TramoDTO(libre=not ocupado)


# --- Reglas comunes --------------------------------------------------------


def _se_solapan(reserva: Reserva, inicio: time | None, fin: time | None) -> bool:
    """Si la reserva coincide, del todo o en parte, con el intervalo [inicio, fin) del mismo día.

    Si cualquiera de los dos no tiene horas, es de día completo y ocupa el día entero.
    """
    if None in (reserva.hora_inicio, reserva.hora_fin, inicio, fin):
        return True
    return reserva.hora_inicio < fin and reserva.hora_fin > inicio


def _comprobar_plazo(fecha: date, hoy: date) -> None:
    """Lanza FechaFueraDePlazo si la fecha no está entre hoy y hoy + 30 días."""
    if not hoy <= fecha <= hoy + timedelta(days=DIAS_DE_ANTELACION):
        raise FechaFueraDePlazo()


def _ha_empezado(fecha: date, inicio: time, ahora: datetime) -> bool:
    """Si algo que empieza en esa fecha y hora (de Madrid) ya ha empezado."""
    return datetime.combine(fecha, inicio, tzinfo=ahora.tzinfo) <= ahora
