"""Prueba de regresión: un teléfono manipulado no debe revelar citas ajenas."""

from tests.caracterizacion.conftest import solicitud


def test_historial_no_expone_citas_con_telefono_manipulado(cliente):
    reserva = cliente.post(
        "/citas",
        json=solicitud(telefono="600111111"),
    )
    assert reserva.status_code == 201

    historial = cliente.get("/pacientes/x'%20OR%20'1'='1/citas")

    assert historial.status_code == 200
    assert historial.json() == []
