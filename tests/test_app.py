import unittest
from datetime import datetime, timedelta
from pathlib import Path
from tempfile import TemporaryDirectory

from fastapi.testclient import TestClient
from prometheus_client.parser import text_string_to_metric_families

from app import create_app


INCIDENCIA = {
    "titulo": "Botón inactivo",
    "descripcion": "No guarda",
    "severidad": "alta",
}


class TestAPI(unittest.TestCase):
    def setUp(self):
        scratch = self.enterContext(TemporaryDirectory(dir=Path.cwd()))
        self.db_path = Path(scratch) / "data" / "qa.sqlite3"

    def cliente(self):
        return TestClient(create_app(self.db_path))

    def test_salud_y_documentacion(self):
        with self.cliente() as client:
            respuesta = client.get("/salud")
            self.assertEqual(respuesta.status_code, 200)
            self.assertEqual(respuesta.json(), {"estado": "ok"})
            self.assertEqual(client.get("/docs").status_code, 200)

    def test_registra_y_lista_incidencias_persistidas(self):
        with self.cliente() as client:
            vacia = client.get("/incidencias")
            self.assertEqual(vacia.status_code, 200)
            self.assertEqual(vacia.json(), [])

            respuesta = client.post("/incidencias", json=INCIDENCIA)
            self.assertEqual(respuesta.status_code, 201)
            creada = respuesta.json()
            self.assertIs(type(creada["id"]), int)
            self.assertGreater(creada["id"], 0)
            fecha = datetime.fromisoformat(creada["creada_en"])
            self.assertEqual(fecha.utcoffset(), timedelta(0))
            self.assertEqual({k: creada[k] for k in INCIDENCIA}, INCIDENCIA)

        with self.cliente() as client:
            respuesta = client.get("/incidencias")
            self.assertEqual(respuesta.status_code, 200)
            self.assertEqual(respuesta.json(), [creada])

    def test_rechaza_campos_invalidos_sin_guardar(self):
        with self.cliente() as client:
            for campo, valor in [("severidad", "urgente"), ("titulo", " "), ("descripcion", "")]:
                with self.subTest(campo=campo):
                    respuesta = client.post("/incidencias", json={**INCIDENCIA, campo: valor})
                    self.assertEqual(respuesta.status_code, 422)
                    self.assertEqual(respuesta.json()["detail"][0]["loc"], ["body", campo])
            self.assertEqual(client.get("/incidencias").json(), [])

    def test_metricas_cuentan_solicitudes_por_ruta_y_metodo(self):
        with self.cliente() as client:
            client.get("/salud")
            client.get("/incidencias")
            client.get("/incidencias")
            client.post("/incidencias", json=INCIDENCIA)
            respuesta = client.get("/metrics")
            self.assertEqual(respuesta.status_code, 200)
            self.assertTrue(respuesta.headers["content-type"].startswith("text/plain"))
            muestras = {
                (muestra.labels["method"], muestra.labels["route"]): muestra.value
                for familia in text_string_to_metric_families(respuesta.text)
                for muestra in familia.samples
                if muestra.name == "qa_http_requests_total"
            }
            self.assertEqual(muestras[("GET", "/salud")], 1)
            self.assertEqual(muestras[("GET", "/incidencias")], 2)
            self.assertEqual(muestras[("POST", "/incidencias")], 1)
