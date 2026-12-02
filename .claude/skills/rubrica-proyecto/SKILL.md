---
name: rubrica-proyecto
description: "Trigger: proyecto final, rúbrica, plan, despliegue, Minikube, Helm, Spark, Istio, Chaos Mesh, HPA, Grafana, TCO. Keep all project work aligned with RUBRICA.md."
license: Apache-2.0
metadata:
  author: "SZARES"
  version: "1.0"
---

## Activation Contract

Load before planning, implementing, reviewing, or answering any question about this course project.

## Hard Rules

- Read `RUBRICA.md` first. It is the source of truth and overrides `Proyecto_final_Servicios_Cloud.md` on conflict (for example, Google Compute Engine is replaced by a local Ubuntu VM with Minikube).
- Every task MUST map to at least one criterion `C1`–`C5`. Name it explicitly. If a task maps to none, say so and ask before doing it.
- Never mark a criterion done without demonstrable evidence (command + observed output, or screenshot step).
- Use exactly the tools the rubric names: Ubuntu, Multipass + cloud-init (or isolated Docker subnets), Minikube, Helm, Apache Spark/Hadoop, PV/PVC, HPA, `hey`, Istio, Chaos Mesh, kube-prometheus-stack, Grafana with PromQL, a bash TCO script. Do not swap them for alternatives.
- Every workload MUST declare CPU and memory `requests` and `limits` (C2).
- The database MUST use a PVC that survives a VM restart (C3).
- Reuse the existing FastAPI app (`app.py`) as the workload unless the user decides otherwise.

## Decision Gates

| Situation | Action |
|---|---|
| Choosing C1 path | Ask once: Multipass + cloud-init nodes, or isolated Docker subnets. Record the answer. |
| Plan doc and rubric disagree | Follow the rubric; tell the user what changed. |
| User asks "what is left?" | Answer with the coverage table below. |

## Execution Steps

1. Read `RUBRICA.md` and, if present, `odd/tasks/*.md` to recover progress.
2. Map the request to `C#`.
3. Do the work; record evidence in the feature document.
4. Report updated coverage.

## Output Contract

End project answers with a coverage line: `C1 ✅/⏳/❌ · C2 … · C5 …`, plus the next criterion to tackle.

## References

- `RUBRICA.md` — official rubric text.
- `Proyecto_final_Servicios_Cloud.md` — original proposal; superseded where it conflicts.
