# Registro de incidencias de QA

API local para registrar y consultar defectos ficticios. Usa FastAPI, SQLite y métricas compatibles con Prometheus.

## Iniciar la demo con Docker Compose

Con Docker en ejecución, creá un archivo `.env` en la raíz (Git lo ignora) con esta variable y reemplazá el valor por una contraseña propia:

```dotenv
GRAFANA_ADMIN_PASSWORD=reemplazar-por-una-contrasena-propia
```

Compose usa esa contraseña al crear Grafana por primera vez. Cambiar `.env` después no cambia la contraseña guardada en `grafana_data`.

```bash
docker compose config -q
docker compose up -d --build
docker compose ps
```

- [Swagger](http://127.0.0.1:8000/docs): registrá y consultá incidencias ficticias.
- [Grafana](http://127.0.0.1:3000/d/qa-incidencias): iniciá sesión con `admin` y tu contraseña. El tablero y el origen de datos ya están configurados.

API y Grafana se publican solo en `127.0.0.1`. Prometheus no publica el puerto `9090` en el host. Los tres volúmenes son `qa_data` (SQLite), `prometheus_data` (series) y `grafana_data` (base de datos y preferencias de Grafana).

### Demostrar persistencia y monitoreo

1. Registrá una incidencia y anotá su `id`. Ejecutá `docker compose up -d --force-recreate --no-deps --wait api` y verificá con `GET /incidencias` que aparece el mismo `id`.
2. En Bash (Git Bash, WSL o Linux), generá tráfico durante un minuto para que Prometheus recoja muestras:

   ```bash
   for i in $(seq 1 60); do
     curl -fsS http://127.0.0.1:8000/incidencias >/dev/null || break
     sleep 1
   done
   ```

3. En Grafana, consultá **Solicitudes por segundo** (`sum(rate(qa_http_requests_total[1m]))`). Después ejecutá `docker compose stop api`, esperá al menos 20 segundos y ejecutá `docker compose start api`. **Disponibilidad** (`up{job="api"}`) debe mostrar `1 → 0 → 1`. Confirmá la recuperación en [salud](http://127.0.0.1:8000/salud).

`docker compose down` detiene la demo y conserva sus volúmenes.

## Iniciar solo la API sin Docker

Desde la raíz del proyecto, con Python 3.11 o superior:

```bash
python -m venv .venv
```

Activá el entorno con `source .venv/bin/activate` en Linux/WSL, `source .venv/Scripts/activate` en Git Bash para Windows o `.\.venv\Scripts\Activate.ps1` en PowerShell. Luego ejecutá:

```bash
python -m pip install -r requirements.txt
python -m uvicorn app:app --host 127.0.0.1 --port 8000
```

Abrí [Swagger en /docs](http://127.0.0.1:8000/docs). En `POST /incidencias`, elegí **Try it out** y probá con:

```json
{"titulo":"Botón inactivo","descripcion":"No guarda","severidad":"alta"}
```

| Ruta | Resultado esperado |
| --- | --- |
| `POST /incidencias` | `201` con `id` y `creada_en` (UTC), además de los campos enviados. Una severidad distinta de `baja`, `media` o `alta` devuelve `422`. |
| `GET /incidencias` | `200` con las incidencias por orden de registro. |
| `GET /salud` | `200` si la API responde. |
| `GET /metrics` | Contador `qa_http_requests_total` con etiquetas `method` y `route`. |

SQLite crea `data/qa.sqlite3` al iniciar por primera vez. Para comprobar persistencia, guardá una incidencia, reiniciá Uvicorn y verificá que `GET /incidencias` devuelve el mismo `id`. Definí `QA_DB_PATH` antes de arrancar para usar otro archivo (por ejemplo, `/data/qa.sqlite3` al montar un volumen).

## Ejecutar las pruebas

```bash
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

Las pruebas usan bases temporales; no modifican los datos de la demo. `python scripts/check_compose.py` verifica volúmenes y puertos sin arrancar contenedores.

## Siguiente etapa

La API no incluye autenticación: usá datos ficticios y no la expongas públicamente. El despliegue en Google Cloud con IAP queda para la siguiente etapa; consultá [la propuesta](Proyecto_final_Servicios_Cloud.md) para ver la arquitectura.
