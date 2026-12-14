"""Pruebas de caracterización de cancelación e historial."""

from datetime import timedelta

from tests.caracterizacion.conftest import dia_laborable, solicitud


def test_cancelar_con_antelacion_devuelve_204_y_envia_sms(cliente, buzon_sms):
    reserva = cliente.post("/citas", json=solicitud())
    cita_id = reserva.json()["id"]

    cancelacion = cliente.delete(f"/citas/{cita_id}")

    assert cancelacion.status_code == 204
    mensajes = buzon_sms.mensajes()
    assert len(mensajes) == 2
    assert mensajes[1]["asunto"] == "Cita cancelada"


def test_cancelar_dos_veces_devuelve_409(cliente):
    reserva = cliente.post("/citas", json=solicitud())
    cita_id = reserva.json()["id"]

    primera = cliente.delete(f"/citas/{cita_id}")
    segunda = cliente.delete(f"/citas/{cita_id}")

    assert primera.status_code == 204
    assert segunda.status_code == 409


def test_cancelar_cita_inexistente_devuelve_404(cliente):
    r = cliente.delete("/citas/99999")

    assert r.status_code == 404


def test_cita_cancelada_libera_el_hueco(cliente):
    inicio = dia_laborable(hora=10)
    datos = solicitud(inicio=inicio.isoformat())
    primera = cliente.post("/citas", json=datos)
    profesional = primera.json()["profesional"]

    cancelacion = cliente.delete(f"/citas/{primera.json()['id']}")
    segunda = cliente.post("/citas", json=datos)

    assert cancelacion.status_code == 204
    assert segunda.status_code == 201
    assert segunda.json()["profesional"] == profesional


def test_historial_ordenado_muestra_el_estado_de_cada_cita(cliente):
    inicio = dia_laborable(hora=10)
    citas = []

    for numero, semanas in enumerate((0, 1, 2), start=1):
        fecha = inicio + timedelta(days=7 * semanas)
        reserva = cliente.post(
            "/citas",
            json=solicitud(
                paciente=f"Paciente {numero}",
                telefono="600111222",
                inicio=fecha.isoformat(),
            ),
        )
        assert reserva.status_code == 201
        citas.append(reserva.json())

    cancelacion = cliente.delete(f"/citas/{citas[1]['id']}")
    historial = cliente.get("/pacientes/600111222/citas")

    assert cancelacion.status_code == 204
    assert [cita["inicio"] for cita in historial.json()] == [
        cita["inicio"] for cita in citas
    ]
    assert [cita["estado"] for cita in historial.json()] == [
        "activa",
        "cancelada",
        "activa",
    ]


def test_paciente_sin_citas_recibe_lista_vacia(cliente):
    r = cliente.get("/pacientes/600000000/citas")

    assert r.status_code == 200
    assert r.json() == []


def test_especialidades_devuelve_las_tres_duraciones(cliente):
    r = cliente.get("/especialidades")

    assert r.status_code == 200
    assert r.json() == [
        {"especialidad": "cardiologia", "duracion_min": 45},
        {"especialidad": "dermatologia", "duracion_min": 30},
        {"especialidad": "medicina_general", "duracion_min": 30},
    ]