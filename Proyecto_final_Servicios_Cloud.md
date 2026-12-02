**PROPUESTA DE PROYECTO FINAL · SERVICIOS CLOUD · 100000SI97**

Registro de incidencias de QA en Google Cloud

El proyecto propone desplegar una API que permita registrar y consultar defectos encontrados durante pruebas de software. La aplicación se ejecutará en una máquina virtual de Google Compute Engine. Durante la exposición se crearán los recursos desde la terminal, se construirá la imagen de la aplicación y se comprobará que los datos persisten y que el monitoreo detecta una interrupción.

## Qué hará la aplicación

Un estudiante que actúa como tester registrará incidencias de ejemplo con un título, una descripción y una severidad (baja, media o alta). La API asignará un identificador y una fecha de creación, y permitirá consultar las incidencias registradas. Se utilizarán datos ficticios. FastAPI generará la interfaz de prueba /docs.

| **Operación**     | **Resultado esperado**                                                                    |
|-------------------|-------------------------------------------------------------------------------------------|
| POST /incidencias | Valida los campos y guarda la incidencia en SQLite. Devuelve HTTP 201 y el identificador. |
| GET /incidencias  | Devuelve HTTP 200 y la lista de incidencias almacenadas.                                  |
| GET /salud        | Devuelve HTTP 200 cuando la API responde.                                                 |
| GET /metrics      | Expone la métrica de solicitudes a Prometheus.                                            |

## Aplicación de los contenidos del curso

| **Material del curso**                      | **Evidencia en la exposición**                                                                   |
|---------------------------------------------|--------------------------------------------------------------------------------------------------|
| S03 y S04 · Almacenamiento y Docker         | Construcción de la imagen con Dockerfile y recuperación de registros tras recrear el contenedor. |
| S07 y S08 · Redes y máquinas virtuales      | Creación de una VPC, una subred, una regla de firewall y una VM con gcloud.                      |
| S10 · Prometheus y Grafana                  | Consulta del estado de la API y visualización de una caída y su recuperación.                    |
| S13 y S14 · Arquitectura y buenas prácticas | Diagrama con límites de red, acceso restringido y almacenamiento persistente.                    |

# Arquitectura del despliegue

![Figura 1. Arquitectura del despliegue: estudiante, IAP/SSH, FastAPI, SQLite, Prometheus y Grafana en Docker Compose sobre una VM de Compute Engine](./media/image1.png)

Figura 1. Componentes, conexiones y almacenamiento del prototipo.

### Descripción de la figura 1 (versión legible por IA)

**Anidamiento (de afuera hacia adentro):**

1. Google Cloud: VPC `qa-net`, subred `qa-subnet`.
2. Compute Engine: VM `qa-demo`, Debian 12.
3. Docker Compose: red interna. Contiene cuatro servicios: FastAPI, SQLite, Prometheus y Grafana.

Fuera de Google Cloud está el **Estudiante** (terminal y navegador).

**Componentes:**

| Componente | Ubicación | Puerto / detalle |
|---|---|---|
| Estudiante | Fuera de Google Cloud | Terminal y navegador |
| FastAPI | Docker Compose | Puerto 8000 |
| SQLite | Docker Compose | Volumen `qa_data` |
| Prometheus | Docker Compose | Puerto interno 9090 (no se expone al estudiante) |
| Grafana | Docker Compose | Puerto 3000 |

**Conexiones (origen → destino):**

| # | Origen | Destino | Etiqueta | Nota |
|---|---|---|---|---|
| 1 | Estudiante | FastAPI | IAP / SSH | Túnel SSH hacia el puerto 8000 |
| 2 | Estudiante | Grafana | (sin etiqueta) | Acceso al puerto 3000, por el mismo túnel SSH |
| 3 | FastAPI | SQLite | Lectura y escritura | Datos en el volumen `qa_data` |
| 4 | Prometheus | FastAPI | GET /metrics | Prometheus consulta (scrape) a la API |
| 5 | Grafana | Prometheus | (sin etiqueta) | Grafana consulta a Prometheus como origen de datos |

**Puntos clave:** el estudiante solo llega a FastAPI y Grafana, nunca directamente a Prometheus ni a SQLite. La API es la única que escribe en SQLite. El flujo de métricas va de FastAPI a Prometheus a Grafana. El sentido de la flecha 4 es de Prometheus hacia FastAPI porque Prometheus hace la petición.

```mermaid
flowchart LR
    est["Estudiante<br/>Terminal y navegador"]
    subgraph gcp["Google Cloud · VPC qa-net · subred qa-subnet"]
        subgraph vm["Compute Engine · VM qa-demo · Debian 12"]
            subgraph dc["Docker Compose · red interna"]
                api["FastAPI<br/>Puerto 8000"]
                db[("SQLite<br/>Volumen qa_data")]
                graf["Grafana<br/>Puerto 3000"]
                prom["Prometheus<br/>Puerto interno 9090"]
            end
        end
    end
    est -->|"IAP / SSH"| api
    est --> graf
    api -->|"Lectura y escritura"| db
    prom -->|"GET /metrics"| api
    graf --> prom
```

| **Componente**     | **Configuración prevista**                                                                                                                                                      |
|--------------------|---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Infraestructura    | VM e2-medium en us-central1-a, Debian 12 y disco de arranque de 20 GB. La IP externa efímera permite descargar paquetes e imágenes.                                             |
| Acceso             | VPC personalizada, subred 10.10.0.0/24 y entrada SSH desde IAP. API y Grafana se enlazan a 127.0.0.1 en la VM y se accede por túnel SSH. Prometheus queda en la red de Compose. |
| Aplicación y datos | FastAPI y Uvicorn con un proceso. El volumen qa_data se monta en /data para SQLite. Grafana y Prometheus tienen volúmenes propios para configuración de usuario y series.       |
| Monitoreo          | Prometheus consulta api:8000/metrics cada 5 s. Grafana consulta http://prometheus:9090 y grafica disponibilidad y tráfico.                                                      |

## Alcance operativo

La VM única mantiene corta la instalación y permite reproducir el proyecto en clase. Es un punto único de falla. La prueba de recuperación cubrirá el contenedor de la API. Si se apaga la VM, también se interrumpe el monitoreo que corre dentro de ella.

# Aprovisionamiento por terminal

Ejecutar desde Bash en WSL o Linux, con Google Cloud CLI, una cuenta autenticada y un proyecto con facturación habilitada. La cuenta requiere permisos para activar APIs y crear recursos de Compute Engine, acceso IAP (roles/iap.tunnelResourceAccessor) y acceso SSH con sudo. Si el proyecto aplica OS Login, utilizar los permisos correspondientes, como roles/compute.osAdminLogin.

## 1 Crear la red y la máquina virtual

```bash
gcloud auth login
PROJECT_ID="tu-id-de-proyecto"
ZONE="us-central1-a"
gcloud config set project "$PROJECT_ID"
gcloud services enable compute.googleapis.com iap.googleapis.com

gcloud compute networks create qa-net --subnet-mode=custom
gcloud compute networks subnets create qa-subnet \
  --network=qa-net --region=us-central1 --range=10.10.0.0/24
gcloud compute firewall-rules create qa-allow-iap-ssh \
  --network=qa-net --direction=INGRESS --allow=tcp:22 \
  --source-ranges=35.235.240.0/20 --target-tags=qa-iap
gcloud compute instances create qa-demo \
  --zone="$ZONE" --machine-type=e2-medium --subnet=qa-subnet \
  --tags=qa-iap --image-family=debian-12 \
  --image-project=debian-cloud --boot-disk-size=20GB \
  --boot-disk-type=pd-balanced --boot-disk-auto-delete \
  --no-service-account
gcloud compute instances describe qa-demo --zone="$ZONE" \
  --format='table(name,status,zone)'
```

Comprobar el estado RUNNING y verificar la conexión SSH antes de desplegar la aplicación.

## 2 Transferir los archivos del proyecto

Preparar localmente la carpeta qa-cloud con app.py, requirements.txt, Dockerfile, compose.yaml y prometheus.yml. La configuración de Grafana incluirá el origen de datos de Prometheus y un panel con dos gráficas. Ejecutar desde la carpeta que contiene qa-cloud.

```bash
gcloud compute scp --recurse --tunnel-through-iap --zone="$ZONE" \
  ./qa-cloud qa-demo:~/
gcloud compute ssh qa-demo --tunnel-through-iap --zone="$ZONE"
```

## Configuración que deben contener los archivos

El Dockerfile instalará las dependencias y arrancará Uvicorn en 0.0.0.0:8000. Compose definirá los servicios api, prometheus y grafana, los volúmenes y los puertos de la figura. Prometheus usará job_name: api y target api:8000. La aplicación inicializará la tabla si falta y contará solicitudes por ruta y método con el contador qa_http_requests_total.

# Despliegue y pruebas desde la terminal

## 3 Construir y ejecutar los servicios

Dentro de la VM, instalar Docker Engine y el complemento Compose con el repositorio APT oficial para Debian. Tras agregar el repositorio según la referencia de Docker, ejecutar los siguientes comandos.

```bash
sudo apt update
sudo apt install -y docker-ce docker-ce-cli containerd.io \
  docker-buildx-plugin docker-compose-plugin
sudo systemctl enable --now docker
cd ~/qa-cloud
sudo docker compose config -q
sudo docker compose up -d --build
sudo docker compose ps
```

## 4 Abrir el túnel y probar la API

En otra terminal local, mantener abierto el túnel. En una tercera terminal, ejecutar las pruebas. El panel se verá en http://127.0.0.1:3000 y la documentación interactiva en http://127.0.0.1:8000/docs.

```bash
gcloud compute ssh qa-demo --zone=us-central1-a --tunnel-through-iap \
  -- -N -L 127.0.0.1:8000:127.0.0.1:8000 \
  -L 127.0.0.1:3000:127.0.0.1:3000

BASE=http://127.0.0.1:8000
curl -fsS "$BASE/salud"
curl -si -X POST "$BASE/incidencias" \
  -H 'Content-Type: application/json' \
  -d '{"titulo":"Botón inactivo","descripcion":"No guarda","severidad":"alta"}'
curl -fsS "$BASE/incidencias"
```

Mostrar el HTTP 201 y guardar el identificador. Como prueba de validación, repetir el POST con severidad «urgente» y comprobar que devuelve HTTP 422.

## 5 Comprobar la persistencia

Dentro de la VM, recrear el contenedor de la API. Desde la terminal local, repetir GET /incidencias cuando el servicio responda y comprobar que aparece el mismo identificador.

```bash
sudo docker compose up -d --force-recreate --no-deps api
sudo docker compose logs --tail=30 api
```

# Monitoreo y cierre de la demostración

## 6 Mostrar tráfico y recuperación

En Grafana, preparar dos paneles con las consultas PromQL de la tabla. Antes de detener la API, generar solicitudes durante un minuto desde la terminal local y dejar que Prometheus recoja varias muestras.

| **Panel**               | **Consulta y resultado esperado**                                                                 |
|-------------------------|---------------------------------------------------------------------------------------------------|
| Disponibilidad          | up{job="api"} · El valor pasa de 1 a 0 mientras la API está detenida y vuelve a 1 al iniciarla.   |
| Solicitudes por segundo | sum(rate(qa_http_requests_total[1m])) · Se observa actividad durante las solicitudes de prueba. |

```bash
for i in $(seq 1 60); do
curl -fsS http://127.0.0.1:8000/incidencias >/dev/null
sleep 1
done
```

Desde la VM, detener la API, esperar al menos 20 segundos para registrar la interrupción e iniciarla. Mostrar los cambios en el panel y el HTTP 200 al volver a consultar la API.

```bash
sudo docker compose stop api
sleep 20
sudo docker compose start api
```

## 7 Retirar los recursos de la práctica

La VM, el disco y la IP externa pueden generar cargos. Guardar las evidencias y cualquier dato que se quiera conservar antes de borrar la VM y su disco de arranque. Ejecutar desde la terminal local en el proyecto de la práctica.

```bash
gcloud compute instances delete qa-demo --zone=us-central1-a
gcloud compute firewall-rules delete qa-allow-iap-ssh
gcloud compute networks subnets delete qa-subnet --region=us-central1
gcloud compute networks delete qa-net
```

## Referencias de implementación

Material del curso. Sílabo Servicios Cloud (100000SI97), 2026-2, y laboratorios de las semanas 4, 7, 8 y 10. Clases de arquitectura de las semanas 13 y 14.

[Google Cloud CLI para crear la VM](https://docs.cloud.google.com/sdk/gcloud/reference/compute/instances/create) · [Acceso SSH mediante IAP](https://docs.cloud.google.com/compute/docs/connect/ssh-using-iap)

[Docker Engine en Debian](https://docs.docker.com/engine/install/debian/) · [Docker Compose up](https://docs.docker.com/reference/cli/docker/compose/up/)

[Configuración de Prometheus](https://prometheus.io/docs/prometheus/latest/configuration/configuration/) · [Origen de datos Prometheus en Grafana](https://grafana.com/docs/grafana/latest/datasources/prometheus/configure/)
