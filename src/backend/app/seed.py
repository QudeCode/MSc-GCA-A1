"""Datos iniciales. Borra todo lo que haya y lo vuelve a cargar.

Se lanza desde src/backend con: python -m app.seed
"""

from datetime import time, timedelta

from app import entidades  # noqa: F401
from app.common import service as common_service
from app.common.database import RUTA_BD, recrear_tablas
from app.recursos import service as recursos_service
from app.recursos.model import Equipo, Recurso, Sala, Vehiculo
from app.reservas import service as reservas_service
from app.reservas.model import CrearReservaDTO
from app.usuarios import service as usuarios_service
from app.usuarios.model import Rol

CONTRASENA = "Reservas2026"

USUARIOS = [
    ("raul.quiros", "Raúl Quirós", Rol.RESPONSABLE),
    ("joan.iniesta", "Joan Iniesta", Rol.RESPONSABLE),
    ("jordi.vinyolas", "Jordi Vinyolas", Rol.TRABAJADOR),
    ("carlos.abos", "Carlos Abós", Rol.TRABAJADOR),
    ("sonia.moreno", "Sonia Moreno", Rol.TRABAJADOR),
]

# 10 de cada tipo. El último de cada tipo está inactivo.
SALAS = [
    Sala(nombre="Sala Mediterráneo", descripcion="Sala de reuniones con pantalla y videoconferencia.", ubicacion="Planta 1", capacidad=12),
    Sala(nombre="Sala Pirineo", descripcion="Sala pequeña para reuniones rápidas.", ubicacion="Planta 1", capacidad=4),
    Sala(nombre="Sala Ebro", descripcion="Sala mediana con pizarra blanca.", ubicacion="Planta 1", capacidad=8),
    Sala(nombre="Sala Montseny", descripcion="Sala con mesa en U y proyector fijo.", ubicacion="Planta 2", capacidad=10),
    Sala(nombre="Sala Tajo", descripcion="Sala de formación con puestos individuales.", ubicacion="Planta 2", capacidad=20),
    Sala(nombre="Sala Duero", descripcion="Despacho para entrevistas y reuniones privadas.", ubicacion="Planta 2", capacidad=3),
    Sala(nombre="Sala Guadalquivir", descripcion="Sala grande para presentaciones.", ubicacion="Planta 3", capacidad=30),
    Sala(nombre="Sala Teide", descripcion="Sala de trabajo en equipo con pantalla táctil.", ubicacion="Planta 3", capacidad=6),
    Sala(nombre="Sala Moncayo", descripcion="Sala con vistas, para reuniones con clientes.", ubicacion="Planta 3", capacidad=8),
    Sala(nombre="Sala Gredos", descripcion="Sala en obras.", ubicacion="Planta baja", capacidad=10, activo=False),
]

VEHICULOS = [
    Vehiculo(nombre="Seat León", descripcion="Turismo de cinco plazas.", ubicacion="Aparcamiento, plaza 1", matricula="1234 LBC"),
    Vehiculo(nombre="Seat Ibiza", descripcion="Turismo pequeño para ciudad.", ubicacion="Aparcamiento, plaza 2", matricula="2345 LCD"),
    Vehiculo(nombre="Renault Clio", descripcion="Turismo pequeño para ciudad.", ubicacion="Aparcamiento, plaza 3", matricula="3456 LDF"),
    Vehiculo(nombre="Toyota Corolla", descripcion="Turismo híbrido de cinco plazas.", ubicacion="Aparcamiento, plaza 4", matricula="4567 LFG"),
    Vehiculo(nombre="Nissan Leaf", descripcion="Turismo eléctrico.", ubicacion="Aparcamiento, plaza 5", matricula="5678 LGH"),
    Vehiculo(nombre="Renault Kangoo", descripcion="Furgoneta pequeña para material.", ubicacion="Aparcamiento, plaza 6", matricula="6789 LHJ"),
    Vehiculo(nombre="Ford Transit", descripcion="Furgoneta grande para mudanzas y eventos.", ubicacion="Aparcamiento, plaza 7", matricula="7890 LJK"),
    Vehiculo(nombre="Volkswagen Caddy", descripcion="Furgoneta mixta de cinco plazas.", ubicacion="Aparcamiento, plaza 8", matricula="8901 LKL"),
    Vehiculo(nombre="Dacia Duster", descripcion="Todoterreno para visitas a obra.", ubicacion="Aparcamiento, plaza 9", matricula="9012 LLM"),
    Vehiculo(nombre="Peugeot 308", descripcion="Turismo en el taller.", ubicacion="Aparcamiento, plaza 10", matricula="0123 LMN", activo=False),
]

EQUIPOS = [
    Equipo(nombre="Proyector Epson EB-W51", descripcion="Proyector portátil con cable HDMI.", ubicacion="Almacén, armario 1", numero_serie="EPS-W51-0001"),
    Equipo(nombre="Proyector BenQ MW560", descripcion="Proyector portátil con mando.", ubicacion="Almacén, armario 1", numero_serie="BNQ-560-0002"),
    Equipo(nombre="Portátil Lenovo ThinkPad T14", descripcion="Portátil de 14 pulgadas con cargador.", ubicacion="Almacén, armario 2", numero_serie="LNV-T14-0003"),
    Equipo(nombre="Portátil Dell Latitude 5440", descripcion="Portátil de 14 pulgadas con cargador.", ubicacion="Almacén, armario 2", numero_serie="DEL-5440-0004"),
    Equipo(nombre="Portátil HP EliteBook 840", descripcion="Portátil de 14 pulgadas con cargador.", ubicacion="Almacén, armario 2", numero_serie="HPE-840-0005"),
    Equipo(nombre="Cámara Sony ZV-E10", descripcion="Cámara con objetivo y trípode.", ubicacion="Almacén, armario 3", numero_serie="SNY-ZVE10-0006"),
    Equipo(nombre="Micrófono Rode Wireless GO II", descripcion="Pareja de micrófonos inalámbricos.", ubicacion="Almacén, armario 3", numero_serie="RDE-WG2-0007"),
    Equipo(nombre="Altavoz JBL Charge 5", descripcion="Altavoz portátil con batería.", ubicacion="Almacén, armario 3", numero_serie="JBL-CH5-0008"),
    Equipo(nombre="Tableta iPad Air", descripcion="Tableta con funda y lápiz.", ubicacion="Almacén, armario 4", numero_serie="APL-AIR-0009"),
    Equipo(nombre="Proyector Optoma HD146X", descripcion="Proyector averiado.", ubicacion="Almacén, armario 4", numero_serie="OPT-146X-0010", activo=False),
]

RECURSOS: list[Recurso] = [*SALAS, *VEHICULOS, *EQUIPOS]

# Reservas pendientes, todas de trabajadores para que nazcan pendientes.
# (usuario, recurso, días desde hoy, hora de inicio y de fin o None, motivo).
# Las fechas son relativas a hoy para que estén siempre en plazo y sin empezar.
RESERVAS_PENDIENTES = [
    ("jordi.vinyolas", SALAS[0], 1, (10, 12), "Reunión de planificación del trimestre"),
    ("carlos.abos", SALAS[1], 1, (9, 10), "Entrevista con un candidato"),
    ("sonia.moreno", VEHICULOS[0], 2, None, "Visita a un cliente en Zaragoza"),
    ("jordi.vinyolas", EQUIPOS[0], 3, None, "Presentación en la feria del sector"),
    ("carlos.abos", VEHICULOS[5], 4, None, "Traslado de material al almacén"),
    ("sonia.moreno", SALAS[4], 5, (16, 18), "Formación del equipo nuevo"),
]


def main() -> None:
    recrear_tablas()
    usuarios = {
        usuario: usuarios_service.crear_usuario(usuario, nombre, CONTRASENA, rol)
        for usuario, nombre, rol in USUARIOS
    }
    recursos_service.crear_recursos(RECURSOS)

    # Se crean con el service de reservas, así que cumplen las mismas reglas que la API.
    hoy = common_service.hoy()
    for usuario, recurso, dias, horas, motivo in RESERVAS_PENDIENTES:
        reservas_service.crear_reserva(
            CrearReservaDTO(
                recurso_id=recurso.id,
                fecha=hoy + timedelta(days=dias),
                hora_inicio=time(horas[0]) if horas else None,
                hora_fin=time(horas[1]) if horas else None,
                motivo=motivo,
            ),
            usuarios[usuario],
        )

    inactivos = sum(1 for recurso in RECURSOS if recurso.activo is False)
    print(
        f"Datos iniciales cargados en {RUTA_BD}: {len(USUARIOS)} usuarios, "
        f"{len(RECURSOS)} recursos ({inactivos} inactivos) y "
        f"{len(RESERVAS_PENDIENTES)} reservas pendientes."
    )


if __name__ == "__main__":
    main()
