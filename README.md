# Reservas de recursos compartidos

Aplicación web interna para reservar los recursos que comparte una organización: salas de reuniones, vehículos y equipos. Los usuarios consultan los recursos y su ocupación, piden reservas y cancelan las suyas; un responsable aprueba o rechaza las pendientes.

Es un trabajo de máster. El diseño completo está en `docs/`:

- `docs/enunciado.md`: la idea del proyecto, la arquitectura y las aclaraciones.
- `docs/requisitos.md`: los requisitos funcionales.
- `docs/diagramas/`: diagramas de base de datos y de clases (PlantUML).

## Estado

Por ahora solo existen los esqueletos:

- **Backend:** la aplicación FastAPI, la conexión a SQLite, un endpoint de salud, la entidad `Usuario` y el script de datos iniciales.
- **Frontend:** el proyecto Angular, con una página de inicio que consulta el endpoint de salud y muestra si responden la API y la base de datos.

Todavía no hay recursos, reservas, inicio de sesión ni lógica de negocio.

## Arquitectura

Un monolito con dos partes, backend y frontend, y una base de datos SQLite en un fichero local.

- **Backend:** Python con FastAPI, SQLAlchemy y Pydantic. Capas `controller` → `service` → `repository`, más `model`, que comparten todas.
- **Frontend:** Angular, con capas `presentation`, `data` y `model`.

En las dos partes el código se organiza por módulos: `usuarios`, `recursos`, `reservas` y `common`.

## Requisitos

- Python 3.10
- Node 22, versión 22.22.3 o posterior (la mínima que admite Angular 22)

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

Al arrancar se crean las tablas que no existan.

### Datos iniciales

Con el entorno activado, desde `src/backend`:

```bash
python -m app.seed
```

Borra todas las tablas, con sus datos, las vuelve a crear y carga estos usuarios. Todos tienen la contraseña `Reservas2026`:

| Usuario | Nombre | Rol |
|---|---|---|
| `raul.quiros` | Raúl Quirós | Responsable |
| `joan.iniesta` | Joan Iniesta | Responsable |
| `jordi.vinyolas` | Jordi Vinyolas | Trabajador |
| `carlos.abos` | Carlos Abós | Trabajador |
| `sonia.moreno` | Sonia Moreno | Trabajador |

Para ver lo que hay cargado:

```bash
sqlite3 reservas.db "select usuario, nombre, rol from usuario;"
```

### Comprobación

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

## Puesta en marcha del frontend

Desde la raíz del repositorio:

```bash
cd src/frontend
npm install
npm start
```

La aplicación queda en `http://localhost:4200`. Los dos procesos, backend y frontend, se arrancan por separado, cada uno en su terminal.

El servidor de desarrollo reenvía las peticiones a `/api` al backend en `http://127.0.0.1:8000` (configurado en `src/frontend/proxy.conf.json`). Así el frontend llama a la API con rutas relativas y no hace falta configurar CORS. Si el backend no está arrancado, la página de inicio muestra un mensaje de error.

## Estructura

```
.
├── docs/                     # enunciado, requisitos y diagramas
└── src/
    ├── backend/
    │   ├── requirements.txt
    │   └── app/
    │       ├── main.py       # aplicación FastAPI; crea las tablas al arrancar
    │       ├── seed.py       # datos iniciales (python -m app.seed)
    │       ├── entidades.py  # registra todas las entidades para crear las tablas
    │       ├── common/       # conexión a la base de datos y endpoint de salud
    │       ├── usuarios/     # entidad Usuario y enumerado Rol
    │       ├── recursos/
    │       └── reservas/
    └── frontend/             # proyecto Angular 22
        ├── package.json
        ├── angular.json
        ├── proxy.conf.json   # reenvía /api al backend
        └── src/
            ├── main.ts
            └── app/          # componente raíz, configuración y rutas
                └── common/
                    ├── model/         # tipos de la respuesta de salud
                    ├── data/          # servicio que llama a /api/salud
                    └── presentation/  # página de inicio
```
