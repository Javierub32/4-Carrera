from decimal import Decimal

import pytest

from app.domain.monedero import ImporteInvalido, Monedero, TipoMovimiento


def test_recargar_suma_saldo_y_devuelve_el_evento():
    monedero = Monedero("ana")
    movimiento, evento = monedero.recargar(Decimal("10.00"), "ana@uma.es")
    assert monedero.saldo == Decimal("10.00")
    assert movimiento.tipo == TipoMovimiento.RECARGA
    assert evento.saldo == Decimal("10.00")
    assert evento.email == "ana@uma.es"


def test_no_se_recarga_un_importe_negativo():
    with pytest.raises(ImporteInvalido):
        Monedero("ana").recargar(Decimal("-1"), "ana@uma.es")
