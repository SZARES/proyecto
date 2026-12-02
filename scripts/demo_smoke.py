"""Run the local demo against an isolated Compose project and disposable data."""

import base64
import json
import os
import secrets
import socket
import subprocess
from http.client import RemoteDisconnected
from time import monotonic, sleep
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode
from urllib.request import ProxyHandler, Request, build_opener


AVAILABILITY = 'up{job="api"}'
TRAFFIC = 'sum(rate(qa_http_requests_total[1m]))'
LOCAL_HTTP = build_opener(ProxyHandler({}))


def free_ports():
    with socket.socket() as api, socket.socket() as grafana:
        for sock in (api, grafana):
            sock.bind(("127.0.0.1", 0))
        return api.getsockname()[1], grafana.getsockname()[1]


def request(url, payload=None, headers=None):
    headers = dict(headers or {})
    if payload is not None:
        headers["Content-Type"] = "application/json"
    with LOCAL_HTTP.open(Request(url, data=None if payload is None else json.dumps(payload).encode(),
                                 headers=headers), timeout=4) as response:
        return response.status, json.load(response)


def wait_for(description, probe, timeout=45):
    deadline = monotonic() + timeout
    last = None
    while monotonic() < deadline:
        try:
            last = probe()
            if last:
                return last
        except HTTPError as error:
            if error.code not in (404, 502, 503, 504):
                raise
            last = error
        except (URLError, TimeoutError, RemoteDisconnected, ConnectionResetError) as error:
            last = error
        sleep(1)
    raise RuntimeError(f"{description}: {last!r}")


def main():
    project = f"qa-smoke-{secrets.token_hex(4)}"
    password = secrets.token_urlsafe(24)
    api_port, grafana_port = free_ports()
    api = f"http://127.0.0.1:{api_port}"
    grafana = f"http://127.0.0.1:{grafana_port}"
    env = {**os.environ, "QA_API_PORT": str(api_port), "QA_GRAFANA_PORT": str(grafana_port),
           "GRAFANA_ADMIN_PASSWORD": password}
    auth = {"Authorization": "Basic " + base64.b64encode(f"admin:{password}".encode()).decode()}

    def compose(*args):
        subprocess.run(["docker", "compose", "-p", project, *args], env=env, check=True, timeout=240)

    def metric(expression):
        query = urlencode({"query": expression})
        _, body = request(f"{grafana}/api/datasources/proxy/uid/qa-prometheus/api/v1/query?{query}", headers=auth)
        assert body["status"] == "success", body
        return [float(entry["value"][1]) for entry in body["data"]["result"]]

    print(f"Compose de prueba: {project}", flush=True)
    try:
        compose("up", "-d", "--build", "--wait", "--wait-timeout", "60")
        status, issue = request(f"{api}/incidencias", {
            "titulo": "Prueba Compose", "descripcion": "Registro ficticio", "severidad": "media",
        })
        assert status == 201, status
        compose("up", "-d", "--force-recreate", "--no-deps", "--wait", "--wait-timeout", "60", "api")
        assert request(f"{api}/incidencias") == (200, [issue])
        print(f"SQLite: el ID {issue['id']} sobrevivió a la recreación.", flush=True)

        _, dashboard = wait_for("tablero provisionado", lambda: request(
            f"{grafana}/api/dashboards/uid/qa-incidencias", headers=auth))
        panels = dashboard["dashboard"]["panels"]
        assert len(panels) == 2
        assert sorted(target["expr"] for panel in panels for target in panel["targets"]) == sorted(
            [AVAILABILITY, TRAFFIC])

        def generate_traffic():
            assert request(f"{api}/incidencias")[0] == 200
            return next((value for value in metric(TRAFFIC) if value > 0), None)

        wait_for("API visible en Prometheus", lambda: metric(AVAILABILITY) == [1])
        rate = wait_for("tráfico positivo", generate_traffic)
        print(f"Grafana y Prometheus: ambos paneles provisionados, tráfico {rate:.3f} req/s.", flush=True)
        compose("stop", "api")
        wait_for("detección de caída", lambda: metric(AVAILABILITY) == [0])
        compose("start", "api")
        wait_for("detección de recuperación", lambda: metric(AVAILABILITY) == [1])
        assert request(f"{api}/salud") == (200, {"estado": "ok"})
        print("Disponibilidad: 1 → 0 → 1; salud HTTP 200.", flush=True)
    except Exception:
        compose("ps", "-a")
        raise
    finally:
        compose("down")
        print(f"Contenedores detenidos; volúmenes de {project} conservados.", flush=True)


if __name__ == "__main__":
    main()
