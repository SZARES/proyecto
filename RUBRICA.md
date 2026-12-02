# Rúbrica de evaluación · Proyecto final

Texto publicado por el docente. Es la fuente de verdad del proyecto y reemplaza al plan de `Proyecto_final_Servicios_Cloud.md` cuando se contradicen.

| # | Criterio | Nivel esperado |
|---|---|---|
| C1 | Infraestructura base y redes | Configura la VM Ubuntu sin errores. Utiliza Multipass con Cloud-init para crear nodos secundarios o aísla subredes Docker exitosamente impidiendo el cruce de tráfico no autorizado. |
| C2 | Orquestación K8s y empaquetado | Despliega la solución completa en Minikube aplicando límites restrictivos (cgroups de CPU/Memoria). Empaqueta y despliega mediante Helm Charts estructurados. |
| C3 | Procesamiento y datos locales | Implementa un clúster Apache Spark/Hadoop en contenedores que procesa información simulada. Usa PV y PVC en K8s para que la Base de Datos sobreviva el reinicio de la VM. |
| C4 | Resiliencia, caos y elasticidad | Demuestra resiliencia técnica: El HPA escala al someterse a tráfico intenso (hey), Istio bloquea los fallos de red en cascada, y el clúster soporta la destrucción aleatoria (Chaos Mesh). |
| C5 | Telemetría y dimensionamiento físico | El Stack Kube-Prometheus está operativo mostrando métricas avanzadas (PromQL) en Grafana. Entrega el script bash calculado de los consumos de Potencia/Refrigeración (TCO). |
