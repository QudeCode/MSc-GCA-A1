# Reservas de recursos compartidos

Aplicación web interna para reservar los recursos que comparte una organización: salas de reuniones, vehículos y equipos. Los usuarios consultan los recursos y su ocupación, piden reservas y cancelan las suyas; un responsable aprueba o rechaza las pendientes.

Es un trabajo de máster. El diseño completo está en `docs/`:

- `docs/enunciado.md`: la idea del proyecto, la arquitectura y las aclaraciones.
- `docs/requisitos.md`: los requisitos funcionales.
- `docs/diagramas/`: diagramas de base de datos y de clases (PlantUML).

## Estado

Por ahora solo existe el esqueleto del backend: la aplicación FastAPI, la conexión a SQLite y un endpoint de salud. Todavía no hay entidades, lógica de negocio ni frontend.

## Arquitectura

Un monolito con dos partes, backend y frontend, y una base de datos SQLite en un fichero local.

- **Backend:** Python con FastAPI, SQLAlchemy y Pydantic. Capas `controller` → `service` → `repository`, más `model`, que comparten todas.
- **Frontend (pendiente):** Angular, con capas `presentation`, `data` y `model`.

En las dos partes el código se organiza por módulos: `usuarios`, `recursos`, `reservas` y `common`.

## Requisitos

- Python 3.10
- Node 22 (para el frontend, cuando exista)

No hace falta instalar ninguna base de datos: SQLite usa un fichero local.

## Puesta en marcha del backend

Desde la raíz del repositorio:

```bash
cd src/backend
python3.10 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

La API queda en `http://127.0.0.1:8000`, con la documentación interactiva en `http://127.0.0.1:8000/docs`.

Para comprobar que funciona:

```bash
curl http://127.0.0.1:8000/api/salud
```

Responde `{"base_datos": true}` si la base de datos contesta, o `{"base_datos": false}` con el código 503 si no.

### Configuración

| Variable de entorno | Para qué sirve | Valor por defecto |
|---|---|---|
| `RESERVAS_DB_PATH` | Ruta del fichero SQLite | `src/backend/reservas.db` |

Ejemplo:

```bash
RESERVAS_DB_PATH=/ruta/otra.db uvicorn app.main:app --reload
```

## Estructura

```
.
├── docs/                     # enunciado, requisitos y diagramas
└── src/
    └── backend/
        ├── requirements.txt
        └── app/
            ├── main.py       # aplicación FastAPI
            ├── common/       # conexión a la base de datos y endpoint de salud
            ├── usuarios/
            ├── recursos/
            └── reservas/
```
