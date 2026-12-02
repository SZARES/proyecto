# Plan paso a paso del proyecto final

Resumen de lo que falta para cumplir la [rúbrica](RUBRICA.md). La rúbrica reemplaza a la propuesta original ([Proyecto_final_Servicios_Cloud.md](Proyecto_final_Servicios_Cloud.md)) cuando se contradicen.

## Punto de partida

Ya existe la API de incidencias de QA (`app.py`), con Docker, Prometheus y Grafana probados en local. Esa API es la aplicación que se va a desplegar. Lo demás se construye alrededor de ella.

| Criterio | Ya existe | Falta |
|---|---|---|
| C1 Infraestructura y redes | Nada | VM Ubuntu y redes Docker aisladas |
| C2 Kubernetes y empaquetado | Imagen Docker de la API | Minikube, límites de CPU/RAM, Helm Chart |
| C3 Procesamiento y datos | SQLite | Spark en contenedores, PV y PVC |
| C4 Resiliencia y caos | Nada | HPA con `hey`, Istio, Chaos Mesh |
| C5 Telemetría y TCO | Prometheus y Grafana básicos | kube-prometheus-stack, PromQL avanzado, script TCO |

## Decisión pendiente (paso 0)

La PC tiene 8 GB de RAM, de los cuales 6 GB son utilizables. No alcanza para tener todos los componentes encendidos a la vez.

1. Preguntar al docente si la VM Ubuntu puede estar en la nube (por ejemplo, Google Cloud con créditos de estudiante y 16 GB de RAM).
2. Si la VM debe ser local, la demostración se hace por partes: se enciende un grupo de componentes, se muestra el criterio y se apaga antes del siguiente. Todo se configura con el mínimo de recursos.

Recomendación para C1: una sola VM Ubuntu con redes Docker aisladas, sin nodos Multipass, para evitar la virtualización anidada.

## Pasos

### Paso 1 · VM Ubuntu y redes (C1)

1. Crear la VM Ubuntu (local o en la nube, según el paso 0).
2. Instalar Docker.
3. Crear al menos dos redes Docker aisladas y demostrar que un contenedor de una red no puede comunicarse con uno de la otra.
4. Evidencia: los comandos y su salida, con la conexión bloqueada.

### Paso 2 · Minikube y Helm (C2)

1. Instalar Minikube con el driver Docker y Helm dentro de la VM.
2. Crear un Helm Chart para la API, con Deployment, Service y valores en `values.yaml`.
3. Definir `requests` y `limits` de CPU y memoria en cada contenedor.
4. Evidencia: `helm install` y `kubectl describe pod`, donde se ven los límites.

### Paso 3 · Datos persistentes y Spark (C3)

1. Agregar al chart un PersistentVolume y un PersistentVolumeClaim para la base de datos.
2. Reiniciar la VM y demostrar que las incidencias siguen ahí.
3. Desplegar un clúster Spark mínimo (un master y un worker) en contenedores.
4. Ejecutar un trabajo de Spark que procese datos simulados, por ejemplo incidencias generadas al azar.
5. Evidencia: los datos antes y después del reinicio, y la salida del trabajo de Spark.

### Paso 4 · Resiliencia y caos (C4)

1. Habilitar `metrics-server` y crear un HorizontalPodAutoscaler para la API.
2. Generar tráfico intenso con `hey` y mostrar cómo aumenta la cantidad de pods.
3. Instalar Istio con el perfil mínimo y configurar un circuit breaker que corte los fallos en cascada.
4. Instalar Chaos Mesh, borrar pods al azar y mostrar que el servicio se recupera.
5. Evidencia: `kubectl get hpa -w`, la respuesta del circuit breaker y la recuperación de los pods.

### Paso 5 · Telemetría y TCO (C5)

1. Instalar kube-prometheus-stack con Helm.
2. Crear un tablero de Grafana con consultas PromQL avanzadas (`rate`, `sum by`, `histogram_quantile`).
3. Escribir un script bash que calcule el consumo de energía y de refrigeración y el TCO de la solución.
4. Evidencia: capturas del tablero y la salida del script.

### Paso 6 · Ensayo de la exposición

1. Escribir el guion de la demostración en el orden C1 → C5.
2. Ensayar la demostración completa al menos una vez y anotar cuánta RAM usa cada parte.
3. Guardar todas las evidencias antes de la exposición.

## Estado

`C1 ⏳ · C2 ❌ · C3 ❌ · C4 ❌ · C5 ⏳` → siguiente: paso 0 (consultar al docente) y paso 1.
