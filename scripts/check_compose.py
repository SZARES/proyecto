"""Validate the demo's Compose configuration, without starting containers."""

import json
import os
import subprocess


def main():
    config = json.loads(subprocess.check_output(
        ["docker", "compose", "config", "--format", "json"],
        env={**os.environ, "QA_API_PORT": "8000", "QA_GRAFANA_PORT": "3000",
             "GRAFANA_ADMIN_PASSWORD": "only-for-config-validation"},
    ))
    services = config["services"]
    assert set(services) == {"api", "prometheus", "grafana"}
    assert set(config["volumes"]) == {"qa_data", "prometheus_data", "grafana_data"}
    for service, volume, target in (
        ("api", "qa_data", "/data"),
        ("prometheus", "prometheus_data", "/prometheus"),
        ("grafana", "grafana_data", "/var/lib/grafana"),
    ):
        assert [(m["source"], m["target"]) for m in services[service]["volumes"]
                if m["type"] == "volume"] == [(volume, target)]
    for service, port in (("api", 8000), ("grafana", 3000)):
        assert [(p["host_ip"], p["target"], str(p["published"]))
                for p in services[service]["ports"]] == [("127.0.0.1", port, str(port))]
    assert not services["prometheus"].get("ports")
    print("Compose: tres volúmenes independientes y puertos restringidos a loopback.")


if __name__ == "__main__":
    main()
