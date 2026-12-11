# Reservas de recursos compartidos

Aplicación web interna para reservar los recursos que comparte una organización: salas de reuniones, vehículos y equipos. Los usuarios consultan los recursos y su ocupación, piden reservas y cancelan las suyas; un responsable aprueba o rechaza las pendientes.

Es un trabajo de máster. El diseño completo está en `docs/`:

- `docs/enunciado.md`: la idea del proyecto, la arquitectura y las aclaraciones.
- `docs/requisitos.md`: los requisitos funcionales.
- `docs/diagramas/`: diagramas de base de datos y de clases (PlantUML).

## Estado

Por ahora solo existen los esqueletos:

- **Backend:** la aplicación FastAPI, la conexión a SQLite, un endpoint de salud, el script de datos iniciales, el inicio de sesión con JWT, la forma común de los errores y la consulta de recursos (lista con filtro por tipo y detalle).
- **Frontend:** el proyecto Angular, con página de login, cabecera con el usuario conectado y cierre de sesión, y la lista de recursos como página de inicio: pestañas para filtrar por tipo y una página de detalle de cada recurso.

Todavía no hay reservas.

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

También carga 30 recursos: 10 salas, 10 vehículos y 10 equipos. El último de cada tipo está inactivo (ids 10, 20 y 30), así que la API devuelve 27. No carga reservas.

Para ver lo que hay cargado:

```bash
sqlite3 reservas.db "select usuario, nombre, rol from usuario;"
sqlite3 reservas.db "select id, tipo, nombre, activo from recurso;"
```

### Comprobación

Para comprobar que funciona:

```bash
curl http://127.0.0.1:8000/api/salud
```

Responde `{"base_datos": true}` si la base de datos contesta, o `{"base_datos": false}` con el código 503 si no.

### Endpoints

| Método y ruta | Sesión | Qué hace |
|---|---|---|
| `GET /api/salud` | No | Dice si la base de datos responde. |
| `POST /api/auth/login` | No | Recibe `{"usuario", "contrasena"}` y devuelve `{"token", "usuario": {"id", "usuario", "nombre", "rol"}}`. |
| `GET /api/usuarios/yo` | Sí | Devuelve el usuario del token. |
| `GET /api/recursos` | Sí | Lista los recursos activos. Admite el filtro `?tipo=SALA`, `VEHICULO` o `EQUIPO`. |
| `GET /api/recursos/{id}` | Sí | Detalle de un recurso activo. |

Cada recurso tiene `id`, `tipo`, `nombre`, `descripcion`, `ubicacion` y `modalidad` (`POR_HORAS` en las salas y `DIA_COMPLETO` en vehículos y equipos), y solo el dato propio de su tipo: `capacidad`, `matricula` o `numero_serie`.

El token es un JWT de 8 horas que se envía en cada petición con la cabecera `Authorization: Bearer <token>`. El servidor no guarda las sesiones. En `/docs` se puede probar con el botón «Authorize».

Ejemplo:

```bash
curl -s -X POST http://127.0.0.1:8000/api/auth/login \
  -H 'Content-Type: application/json' \
  -d '{"usuario":"raul.quiros","contrasena":"Reservas2026"}'

curl -s http://127.0.0.1:8000/api/usuarios/yo -H "Authorization: Bearer <token>"
curl -s "http://127.0.0.1:8000/api/recursos?tipo=SALA" -H "Authorization: Bearer <token>"
```

### Errores

Todos los errores tienen la misma forma, `{"codigo": "...", "mensaje": "..."}`. El mensaje está en español y está pensado para mostrarse tal cual.

| Código | HTTP | Cuándo |
|---|---|---|
| `CREDENCIALES_INVALIDAS` | 401 | Usuario o contraseña incorrectos en el login. |
| `SESION_REQUERIDA` | 401 | Falta el token en un endpoint con sesión. |
| `SESION_CADUCADA` | 401 | El token ha pasado sus 8 horas. |
| `SESION_INVALIDA` | 401 | El token está mal formado o mal firmado, o su usuario ya no existe. |
| `PERMISO_DENEGADO` | 403 | El endpoint exige el rol RESPONSABLE. |
| `RECURSO_NO_ENCONTRADO` | 404 | El recurso no existe o está inactivo. |
| `VALIDACION` | 422 | La petición no tiene la forma esperada. |
| `NO_ENCONTRADO` | 404 | La ruta no existe. |
| `METODO_NO_PERMITIDO` | 405 | La ruta no admite ese método. |
| `ERROR_INTERNO` | 500 | Error no previsto. El detalle solo queda en el log del servidor. |

### Configuración

| Variable de entorno | Para qué sirve | Valor por defecto |
|---|---|---|
| `RESERVAS_DB_PATH` | Ruta del fichero SQLite | `src/backend/reservas.db` |
| `RESERVAS_JWT_SECRET` | Clave con la que se firman los tokens | Una clave fija de desarrollo, escrita en el código |

La clave por defecto solo sirve para desarrollo en local: fuera de local hay que definir `RESERVAS_JWT_SECRET` con un valor propio. Si cambia la clave, los tokens emitidos con la anterior dejan de valer.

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

El servidor de desarrollo reenvía las peticiones a `/api` al backend en `http://127.0.0.1:8000` (configurado en `src/frontend/proxy.conf.json`). Así el frontend llama a la API con rutas relativas y no hace falta configurar CORS. Si el backend no contesta, las páginas muestran un mensaje de error genérico.

Sin sesión, cualquier ruta lleva a `/login`. Tras entrar, la página de inicio es `/recursos`, y el detalle de cada recurso está en `/recursos/{id}`.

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
    │       ├── common/       # base de datos, endpoint de salud y errores comunes
    │       ├── usuarios/     # entidad Usuario, inicio de sesión y control de rol
    │       ├── recursos/     # entidades Recurso, Sala, Vehiculo y Equipo, y su consulta
    │       └── reservas/
    └── frontend/             # proyecto Angular 22
        ├── package.json
        ├── angular.json
        ├── proxy.conf.json   # reenvía /api al backend
        └── src/
            ├── main.ts
            └── app/          # componente raíz, configuración y rutas
                ├── common/
                │   ├── model/         # tipo de los errores de la API
                │   └── data/          # mensaje de error que se muestra
                ├── usuarios/
                │   ├── model/         # tipos de usuario y rol
                │   ├── data/          # servicio de sesión e interceptor del token
                │   └── presentation/  # login, cabecera y guards de sesión
                └── recursos/
                    ├── model/         # tipos de recurso, con sus etiquetas
                    ├── data/          # servicio que llama a /api/recursos
                    └── presentation/  # lista con pestañas por tipo y detalle
```
