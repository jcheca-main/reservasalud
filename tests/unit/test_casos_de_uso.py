"""Pruebas unitarias de los casos de uso, sin base de datos ni red."""

from datetime import datetime, timedelta

import pytest

from citas_api.aplicacion.citas import (
    CancelarCita,
    ConsultarHistorial,
    ReservarCita,
)
from citas_api.dominio.errores import (
    CitaNoEncontrada,
    OperacionNoPermitida,
    SinDisponibilidad,
)
from citas_api.dominio.modelos import Cita, Profesional
from tests.unit.dobles import NotificadorEspia, RepositorioEnMemoria, RelojFijo


AHORA = datetime(2026, 11, 23, 9, 0)  # lunes
LUNES_10 = "2026-11-30T10:00:00"


@pytest.fixture
def repo():
    return RepositorioEnMemoria()


@pytest.fixture
def espia():
    return NotificadorEspia()


@pytest.fixture
def reservar(repo, espia):
    return ReservarCita(repo, espia, RelojFijo(AHORA))


def _guardar_cita(repo, inicio: datetime) -> Cita:
    profesional = Profesional(4, "Dr. Pablo Santos", "dermatologia")
    cita = Cita(
        None,
        profesional,
        "Paciente Uno",
        "600111222",
        "dermatologia",
        inicio,
        inicio + timedelta(minutes=30),
    )
    return repo.guardar(cita)


def test_reserva_asigna_primer_profesional_libre_y_notifica(reservar, espia):
    cita = reservar("Paciente Uno", "600 111 222", "dermatologia", LUNES_10)

    assert (cita.id, cita.profesional.nombre) == (1, "Dr. Pablo Santos")
    assert cita.fin == datetime(2026, 11, 30, 10, 30)
    assert espia.enviados == [
        (
            "600111222",
            "Cita confirmada",
            "ReservaSalud: cita de dermatologia el 30/11/2026 a las 10:00"
            " con Dr. Pablo Santos. Ref. 1",
        )
    ]


def test_segunda_reserva_a_la_misma_hora_va_al_siguiente(reservar):
    reservar("Paciente A", "600111222", "dermatologia", LUNES_10)

    segunda = reservar("Paciente B", "600111333", "dermatologia", LUNES_10)

    assert segunda.profesional.id == 5


def test_sin_profesionales_libres_no_envia_otro_sms(reservar, espia):
    reservar("Paciente A", "600111222", "dermatologia", LUNES_10)
    reservar("Paciente B", "600111333", "dermatologia", LUNES_10)
    mensajes_antes = len(espia.enviados)

    with pytest.raises(SinDisponibilidad):
        reservar("Paciente C", "600111444", "dermatologia", LUNES_10)

    assert len(espia.enviados) == mensajes_antes


def test_cancelar_cita_inexistente_lanza_error_y_no_notifica(repo, espia):
    cancelar = CancelarCita(repo, espia, RelojFijo(AHORA))

    with pytest.raises(CitaNoEncontrada):
        cancelar(999)

    assert espia.enviados == []


def test_cancelar_cita_pasada_lanza_error_y_no_notifica(repo, espia):
    cita = _guardar_cita(repo, AHORA - timedelta(minutes=1))
    cancelar = CancelarCita(repo, espia, RelojFijo(AHORA))

    with pytest.raises(OperacionNoPermitida, match="La cita ya ha pasado"):
        cancelar(cita.id)

    assert repo.obtener(cita.id).estado == "activa"
    assert espia.enviados == []


@pytest.mark.parametrize(
    ("minutos_sobre_24_horas", "permitida"),
    [
        pytest.param(1, True, id="24-horas-y-1-minuto"),
        pytest.param(0, True, id="exactamente-24-horas"),
        pytest.param(-1, False, id="23-horas-59-minutos"),
    ],
)
def test_cancelar_limite_de_24_horas(
    repo, espia, minutos_sobre_24_horas, permitida
):
    inicio = AHORA + timedelta(hours=24, minutes=minutos_sobre_24_horas)
    cita = _guardar_cita(repo, inicio)
    cancelar = CancelarCita(repo, espia, RelojFijo(AHORA))

    if permitida:
        cancelar(cita.id)

        assert repo.obtener(cita.id).estado == "cancelada"
        assert espia.enviados[0][0:2] == ("600111222", "Cita cancelada")
    else:
        with pytest.raises(
            OperacionNoPermitida,
            match="Solo se puede cancelar con 24 horas de antelación",
        ):
            cancelar(cita.id)

        assert repo.obtener(cita.id).estado == "activa"
        assert espia.enviados == []


def test_consultar_historial_normaliza_espacios_del_telefono(repo):
    _guardar_cita(repo, datetime(2026, 11, 30, 10, 0))
    consultar = ConsultarHistorial(repo)

    historial = consultar("600 111 222")

    assert len(historial) == 1
    assert historial[0].telefono == "600111222"