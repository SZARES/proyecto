# Demo local de incidencias QA

Alcance: Docker Compose local, sin aprovisionamiento ni acceso a Google Cloud. Referencia: `Proyecto_final_Servicios_Cloud.md`.

## Specs

- S1: «Apruebo la demo local con multiagentes».
- S2: «El tablero debe tener los dos paneles de tu documento. Son up{job="api"} y sum(rate(qa_http_requests_total[1m])). El plan solo dice «disponibilidad y tráfico».»
- S3: «Volúmenes propios para Grafana y Prometheus. Tu documento los menciona y el plan solo habla de qa_data.»

## Tasks

- T1 — S1, S3 — Docker/Compose y guía, padre — comprobado con stack; tres volúmenes creados y conservados — commit: `33f7fc6`.
- T2 — S2 — Provisionamiento Prometheus y Grafana, en paralelo con T1 — ambas consultas verificadas en ejecución — commit: `33f7fc6`.
- T3 — S1–S3 — Comprobar persistencia, tráfico y disponibilidad 1 → 0 → 1 con stack aislado; verificación independiente — prueba propia y verificación independiente aprobadas (S1–S3) — commit: `33f7fc6`.

## Log

L1:

> Apruebo la demo local con multiagentes
> El tablero debe tener los dos paneles de tu documento. Son up{job="api"} y sum(rate(qa_http_requests_total[1m])). El plan solo dice «disponibilidad y tráfico».
> Volúmenes propios para Grafana y Prometheus. Tu documento los menciona y el plan solo habla de qa_data.

Risk: item 5 (Docker build, local deployment and dependencies).

L2: `python scripts/check_compose.py` dio RED sin `compose.yaml`; luego GREEN con los tres volúmenes y los puertos esperados. Las cuatro pruebas de API pasaron. El subagente de monitoreo entregó las cuatro configuraciones y validó el JSON y el contrato estático; YAML no se analizó con PyYAML (no instalado). El verificador independiente continúa en ejecución.

L3: El smoke aislado (job-3, salida 1) creó los tres volúmenes y comprobó que SQLite conservó el ID 1 al recrear API. Grafana cerró la conexión al consultar el tablero (`RemoteDisconnected`), antes de las comprobaciones PromQL. La prueba de regresión previa al ajuste agotó su tiempo límite de 10 s (fallo). Se ajustó el sondeo local para tolerar desconexiones temporales sin ocultar HTTP 401. Pasaron seis pruebas; nueva comprobación de extremo a extremo iniciada (job-4).

L4: Job-4 terminó con salida 0. Comprobó ID 1 después de recrear la API, dos paneles provisionados con las expresiones exactas, 0,060 req/s y disponibilidad 1 → 0 → 1 con HTTP 200 al final. El stack de prueba se detuvo y se conservaron sus tres volúmenes. El verificador independiente confirmó el contrato estático, los tres volúmenes y la persistencia de SQLite, y reprodujo el fallo de conexión en su copia anterior a la corrección.

L5: El recheck independiente (mx5k4u4z-3-2obu) aprobó S1–S3 en una copia idéntica del candidato corregido. Las dos pruebas enfocadas y el smoke salieron con código 0: mismo ID, dos paneles activos, 0,048 req/s, disponibilidad 1 → 0 → 1 y HTTP 200. Se detuvo su stack y se conservaron los tres volúmenes de prueba. Se observó un `ResourceWarning` no bloqueante en la prueba HTTP 401.
