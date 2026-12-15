from datetime import datetime

from fastapi.testclient import TestClient

from citas_api.api.app import Dependencias, crear_app
from tests.unit.dobles import NotificadorEspia, RelojFijo, RepositorioEnMemoria


def crear_cliente() -> TestClient:
    deps = Dependencias(
        RepositorioEnMemoria(),
        NotificadorEspia(),
        RelojFijo(datetime(2026, 11, 23, 9, 0)),
    )
    return TestClient(crear_app(deps))


def test_cita_inexistente_devuelve_404():
    cliente = crear_cliente()

    respuesta = cliente.delete("/citas/999")

    assert respuesta.status_code == 404
    assert "detail" in respuesta.json()


def test_especialidad_desconocida_devuelve_422():
    cliente = crear_cliente()

    respuesta = cliente.post(
        "/citas",
        json={
            "paciente": "Paciente de prueba",
            "telefono": "600111222",
            "especialidad": "oftalmologia",
            "inicio": "2026-11-30T10:00:00",
        },
    )

    assert respuesta.status_code == 422
    assert "detail" in respuesta.json()
