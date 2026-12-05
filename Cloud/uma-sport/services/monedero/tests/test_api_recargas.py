import asyncio

from tests.conftest import ANA, eventos_publicados


def euros(centimos: int) -> dict:
    return {"importe": {"centimos": centimos, "moneda": "EUR"}}


async def test_recargar_y_consultar(cliente):
    respuesta = await cliente.post("/v1/monedero/recargas", json=euros(1550), headers=ANA)
    assert respuesta.status_code == 201
    recarga = respuesta.json()
    assert recarga["saldo"] == {"centimos": 1550, "moneda": "EUR"}
    assert respuesta.headers["Location"] == f"/v1/monedero/movimientos/{recarga['movimiento']['id']}"
    assert respuesta.headers["Cache-Control"] == "no-store"

    monedero = (await cliente.get("/v1/monedero", headers=ANA)).json()
    assert monedero["saldo"]["centimos"] == 1550
    movimiento = (await cliente.get(respuesta.headers["Location"], headers=ANA)).json()
    assert movimiento["tipo"] == "RECARGA"


async def test_la_recarga_publica_monedero_recargado(cliente):
    await cliente.post("/v1/monedero/recargas", json=euros(500), headers=ANA)
    eventos_publicados.mock.assert_called_once()
    evento = eventos_publicados.mock.call_args.args[0]
    assert evento["tipo"] == "MonederoRecargado"
    assert evento["usuario_id"] == "ana"
    assert evento["importe"] == "5.00"  # los mensajes internos mantienen su contrato (euros en texto)


async def test_misma_idempotency_key_no_recarga_dos_veces(cliente):
    cabeceras = {**ANA, "Idempotency-Key": "clave-1"}
    primera, segunda = await asyncio.gather(
        cliente.post("/v1/monedero/recargas", json=euros(1000), headers=cabeceras),
        cliente.post("/v1/monedero/recargas", json=euros(1000), headers=cabeceras),
    )
    assert primera.status_code == segunda.status_code == 201
    assert primera.json()["movimiento"]["id"] == segunda.json()["movimiento"]["id"]
    assert (await cliente.get("/v1/monedero", headers=ANA)).json()["saldo"]["centimos"] == 1000
    eventos_publicados.mock.assert_called_once()


async def test_idempotency_key_reutilizada_con_otro_importe(cliente):
    cabeceras = {**ANA, "Idempotency-Key": "clave-2"}
    await cliente.post("/v1/monedero/recargas", json=euros(1000), headers=cabeceras)
    respuesta = await cliente.post("/v1/monedero/recargas", json=euros(2000), headers=cabeceras)
    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "IDEMPOTENCIA_CONFLICTO"


async def test_movimientos_paginados_del_mas_reciente_al_mas_antiguo(cliente):
    for centimos in (100, 200, 300):
        await cliente.post("/v1/monedero/recargas", json=euros(centimos), headers=ANA)
    pagina = (await cliente.get("/v1/monedero/movimientos", params={"por_pagina": 2}, headers=ANA)).json()
    assert [m["importe"]["centimos"] for m in pagina["elementos"]] == [300, 200]
    assert pagina["paginacion"] == {"pagina": 1, "por_pagina": 2, "total": 3, "total_paginas": 2}


async def test_no_se_ven_movimientos_de_otro_usuario(cliente):
    respuesta = await cliente.post("/v1/monedero/recargas", json=euros(100), headers=ANA)
    ajeno = await cliente.get(respuesta.headers["Location"], headers={"X-Usuario-Id": "luis"})
    assert ajeno.status_code == 404
    assert ajeno.json()["codigo"] == "MOVIMIENTO_NO_ENCONTRADO"


async def test_consultar_no_crea_el_monedero(cliente):
    respuesta = await cliente.get("/v1/monedero", headers={"X-Usuario-Id": "nuevo"})
    assert respuesta.json()["saldo"] == {"centimos": 0, "moneda": "EUR"}


async def test_importe_no_valido(cliente):
    respuesta = await cliente.post("/v1/monedero/recargas", json=euros(0), headers=ANA)
    assert respuesta.status_code == 422
    assert respuesta.json()["errores"][0]["campo"] == "importe.centimos"


async def test_sin_usuario(cliente):
    respuesta = await cliente.get("/v1/monedero")
    assert respuesta.status_code == 401
    assert respuesta.json()["codigo"] == "NO_AUTENTICADO"
