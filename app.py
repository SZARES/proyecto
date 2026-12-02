import os
import sqlite3
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager, closing
from datetime import UTC, datetime
from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI, Request, Response, status
from prometheus_client import CONTENT_TYPE_LATEST, CollectorRegistry, Counter, generate_latest
from pydantic import BaseModel, StringConstraints


Severidad = Literal["baja", "media", "alta"]


class IncidenciaNueva(BaseModel):
    titulo: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=200)]
    descripcion: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=4000)]
    severidad: Severidad


class Incidencia(IncidenciaNueva):
    id: int
    creada_en: datetime


def create_app(db_path: Path | None = None) -> FastAPI:
    archivo = db_path if db_path is not None else Path(os.getenv("QA_DB_PATH", "data/qa.sqlite3"))

    @asynccontextmanager
    async def lifespan(_: FastAPI) -> AsyncIterator[None]:
        archivo.parent.mkdir(parents=True, exist_ok=True)
        with closing(sqlite3.connect(archivo)) as conexion, conexion:
            conexion.execute(
                """
                CREATE TABLE IF NOT EXISTS incidencias (
                    id INTEGER PRIMARY KEY,
                    titulo TEXT NOT NULL,
                    descripcion TEXT NOT NULL,
                    severidad TEXT NOT NULL CHECK (severidad IN ('baja', 'media', 'alta')),
                    creada_en TEXT NOT NULL
                )
                """
            )
        yield

    app = FastAPI(title="Registro de incidencias de QA", lifespan=lifespan)
    registro = CollectorRegistry()
    solicitudes = Counter(
        "qa_http_requests_total", "Solicitudes HTTP por ruta y método.", ("method", "route"), registry=registro
    )

    @app.middleware("http")
    async def contar_solicitudes(request: Request, call_next) -> Response:
        try:
            return await call_next(request)
        finally:
            ruta = getattr(request.scope.get("route"), "path", None)
            if ruta is not None and ruta != "/metrics":
                solicitudes.labels(method=request.method, route=ruta).inc()

    @app.get("/salud")
    def salud() -> dict[str, str]:
        return {"estado": "ok"}

    @app.post("/incidencias", status_code=status.HTTP_201_CREATED)
    def registrar(incidencia: IncidenciaNueva) -> Incidencia:
        creada_en = datetime.now(UTC)
        with closing(sqlite3.connect(archivo)) as conexion, conexion:
            cursor = conexion.execute(
                """
                INSERT INTO incidencias (titulo, descripcion, severidad, creada_en)
                VALUES (?, ?, ?, ?)
                """,
                (incidencia.titulo, incidencia.descripcion, incidencia.severidad, creada_en.isoformat()),
            )
        return Incidencia(id=cursor.lastrowid, creada_en=creada_en, **incidencia.model_dump())

    @app.get("/incidencias")
    def listar() -> list[Incidencia]:
        with closing(sqlite3.connect(archivo)) as conexion:
            conexion.row_factory = sqlite3.Row
            filas = conexion.execute(
                "SELECT id, titulo, descripcion, severidad, creada_en FROM incidencias ORDER BY id"
            ).fetchall()
        return [Incidencia.model_validate(dict(fila)) for fila in filas]

    @app.get("/metrics", include_in_schema=False)
    def metrics() -> Response:
        return Response(generate_latest(registro), headers={"Content-Type": CONTENT_TYPE_LATEST})

    return app


app = create_app()
