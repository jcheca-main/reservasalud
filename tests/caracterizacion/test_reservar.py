"""Pruebas de caracterización del comportamiento de las reservas."""

from datetime import timedelta

import pytest

from tests.caracterizacion.conftest import dia_laborable, solicitud


def test_cardiologia_dura_45_minutos_y_asigna_primera_profesional(cliente):
    inicio = dia_laborable(hora=9)

    r = cliente.post(
        "/citas",
        json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat()),
    )

    assert r.status_code == 201
    assert r.json()["fin"] == (inicio + timedelta(minutes=45)).isoformat()
    assert r.json()["profesional"] == "Dra. Lucía Ferrer"


def test_hora_ocupada_asigna_el_siguiente_profesional(cliente):
    inicio = dia_laborable(hora=10)

    primera = cliente.post(
        "/citas",
        json=solicitud(paciente="Paciente Uno", inicio=inicio.isoformat()),
    )
    segunda = cliente.post(
        "/citas",
        json=solicitud(paciente="Paciente Dos", inicio=inicio.isoformat()),
    )

    assert primera.status_code == 201
    assert segunda.status_code == 201
    assert primera.json()["profesional"] == "Dr. Pablo Santos"
    assert segunda.json()["profesional"] != primera.json()["profesional"]


def test_todos_los_profesionales_ocupados_devuelven_409(cliente):
    inicio = dia_laborable(hora=10)

    for paciente in ("Paciente Uno", "Paciente Dos"):
        r = cliente.post(
            "/citas",
            json=solicitud(paciente=paciente, inicio=inicio.isoformat()),
        )
        assert r.status_code == 201

    tercera = cliente.post(
        "/citas",
        json=solicitud(paciente="Paciente Tres", inicio=inicio.isoformat()),
    )

    assert tercera.status_code == 409
    assert tercera.json() == {"detail": "No hay profesionales libres"}


def test_telefono_con_espacios_se_normaliza_en_el_sms(cliente, buzon_sms):
    r = cliente.post(
        "/citas",
        json=solicitud(telefono="+34 600 111 222"),
    )

    assert r.status_code == 201
    assert buzon_sms.mensajes()[0]["para"] == "34600111222@sms.reservasalud.test"


def test_texto_exacto_del_sms_de_confirmacion(cliente, buzon_sms):
    inicio = dia_laborable(hora=10)

    r = cliente.post(
        "/citas",
        json=solicitud(inicio=inicio.isoformat()),
    )

    assert r.status_code == 201
    assert buzon_sms.mensajes()[0]["texto"] == (
        f"ReservaSalud: cita de dermatologia el {inicio:%d/%m/%Y} "
        "a las 10:00 con Dr. Pablo Santos. Ref. 1"
    )


@pytest.mark.parametrize(
    ("cambios", "detalle"),
    [
        ({"especialidad": "traumatologia"}, "Especialidad desconocida"),
        ({"paciente": ""}, "Faltan datos del paciente"),
        ({"telefono": "123"}, "Teléfono no válido"),
        ({"telefono": "600-111-222"}, "Teléfono no válido"),
        ({"inicio": "esto-no-es-una-fecha"}, "Fecha no válida"),
        (
            {"inicio": "2000-01-01T10:00:00"},
            "No se puede reservar en el pasado",
        ),
    ],
)
def test_datos_no_validos_devuelven_422_sin_sms(
    cliente, buzon_sms, cambios, detalle
):
    r = cliente.post("/citas", json=solicitud(**cambios))

    assert r.status_code == 422
    assert r.json() == {"detail": detalle}
    assert buzon_sms.mensajes() == []


def test_cardiologia_a_las_1015_se_asigna_aunque_solape_con_las_1000(cliente):
    inicio = dia_laborable(hora=10)
    diez = cliente.post(
        "/citas",
        json=solicitud(especialidad="cardiologia", inicio=inicio.isoformat()),
    )
    diez_y_cuarto = cliente.post(
        "/citas",
        json=solicitud(
            especialidad="cardiologia",
            inicio=(inicio + timedelta(minutes=15)).isoformat(),
        ),
    )

    # Comportamiento actual: la ocupación solo compara la hora de inicio.
    assert diez.status_code == 201
    assert diez_y_cuarto.status_code == 201
    assert diez_y_cuarto.json()["profesional"] == diez.json()["profesional"]