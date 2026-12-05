from datetime import UTC, date, datetime
from decimal import Decimal

from app.domain.pista import HORA_APERTURA, HORA_CIERRE, Pista


def nueva_pista() -> Pista:
    return Pista("padel-1", "Pádel 1", "padel", True, Decimal("6.00"))


def test_abrir_dias_crea_una_franja_por_hora():
    pista = nueva_pista()
    nuevas = pista.abrir_dias(date(2026, 11, 3), 2)
    assert len(nuevas) == 2 * (HORA_CIERRE - HORA_APERTURA)


def test_las_horas_de_apertura_son_locales():
    pista = nueva_pista()
    invierno = pista.abrir_dias(date(2026, 11, 3), 1)[0]  # Madrid en noviembre: UTC+1
    verano = pista.abrir_dias(date(2026, 7, 3), 1)[0]  # Madrid en julio: UTC+2
    assert invierno.inicio == datetime(2026, 11, 3, 8, tzinfo=UTC)
    assert verano.inicio == datetime(2026, 7, 3, 7, tzinfo=UTC)


def test_abrir_dias_no_duplica_franjas():
    pista = nueva_pista()
    pista.abrir_dias(date(2026, 11, 3), 1)
    assert pista.abrir_dias(date(2026, 11, 3), 1) == []


def test_libres_usa_el_dia_civil_de_la_pista():
    pista = nueva_pista()
    pista.abrir_dias(date(2026, 11, 3), 2)
    libres = pista.libres(date(2026, 11, 4))
    assert len(libres) == HORA_CIERRE - HORA_APERTURA
    assert {f.inicio.astimezone(pista.zona).date() for f in libres} == {date(2026, 11, 4)}
