"""Pruebas de caracterización del horario de consulta."""

from datetime import timedelta

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud


@pytest.mark.parametrize(
    ("hora", "minuto", "codigo", "detalle"),
    [
        pytest.param(7, 45, 422, "Fuera del horario de consulta", id="antes-apertura"),
        pytest.param(8, 15, 201, None, id="dentro-del-horario"),
        pytest.param(19, 45, 422, "Fuera del horario de consulta", id="despues-del-ultimo-inicio"),
        pytest.param(8, 5, 422, "Las citas empiezan cada 15 minutos", id="minuto-no-multiplo"),
    ],
)
def test_clases_de_equivalencia_del_horario(cliente, hora, minuto, codigo, detalle):
    inicio = dia_laborable(hora=hora, minuto=minuto)

    r = cliente.post(
        "/citas",
        json=solicitud(inicio=inicio.isoformat()),
    )

    assert r.status_code == codigo
    if detalle is not None:
        assert r.json() == {"detail": detalle}


@pytest.mark.parametrize(
    ("hora", "minuto", "codigo"),
    [
        pytest.param(7, 45, 422, id="apertura-justo-debajo"),
        pytest.param(8, 0, 201, id="apertura-en-el-limite"),
        pytest.param(8, 15, 201, id="apertura-justo-encima"),
        pytest.param(19, 15, 201, id="ultimo-inicio-justo-debajo"),
        pytest.param(19, 30, 201, id="ultimo-inicio-en-el-limite"),
        pytest.param(19, 45, 422, id="ultimo-inicio-justo-encima"),
    ],
)
def test_limites_del_horario(cliente, hora, minuto, codigo):
    inicio = dia_laborable(hora=hora, minuto=minuto)

    r = cliente.post(
        "/citas",
        json=solicitud(inicio=inicio.isoformat()),
    )

    assert r.status_code == codigo


def test_no_se_reserva_en_fin_de_semana(cliente):
    laborable = dia_laborable(dias_vista=14, hora=10)
    sabado = laborable + timedelta(days=5 - laborable.weekday())

    r = cliente.post(
        "/citas",
        json=solicitud(inicio=sabado.isoformat()),
    )

    assert r.status_code == 422
    assert r.json() == {"detail": "La consulta no abre en fin de semana"}


def test_cardiologia_a_las_1930_termina_despues_del_cierre(cliente):
    inicio = dia_laborable(hora=19, minuto=30)

    r = cliente.post(
        "/citas",
        json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat()),
    )

    assert r.status_code == 201
    assert r.json()["fin"] == (inicio + timedelta(minutes=45)).isoformat()
