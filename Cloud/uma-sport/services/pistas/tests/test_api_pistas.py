from app.domain.pista import HORA_APERTURA, HORA_CIERRE
from tests.conftest import ADMIN


def test_catalogo_paginado_y_cacheable(cliente):
    respuesta = cliente.get("/v1/pistas", params={"por_pagina": 2})
    assert respuesta.status_code == 200
    assert respuesta.headers["Cache-Control"] == "public, max-age=60"
    cuerpo = respuesta.json()
    assert [p["id"] for p in cuerpo["elementos"]] == ["padel-1", "padel-2"]
    assert cuerpo["paginacion"] == {"pagina": 1, "por_pagina": 2, "total": 3, "total_paginas": 2}


def test_catalogo_filtrado_por_deporte(cliente):
    cuerpo = cliente.get("/v1/pistas", params={"deporte": "tenis"}).json()
    assert [p["id"] for p in cuerpo["elementos"]] == ["tenis-1"]


def test_el_precio_va_en_centimos_con_su_moneda(cliente):
    pista = cliente.get("/v1/pistas/padel-1").json()
    assert pista["precio_hora"] == {"centimos": 600, "moneda": "EUR"}
    assert pista["zona_horaria"] == "Europe/Madrid"


def test_franjas_libres_de_un_dia(cliente, manana):
    respuesta = cliente.get("/v1/pistas/padel-1/franjas", params={"fecha": manana.isoformat()})
    assert respuesta.status_code == 200
    franjas = respuesta.json()
    assert len(franjas) == HORA_CIERRE - HORA_APERTURA
    assert franjas[0]["precio"] == {"centimos": 600, "moneda": "EUR"}
    assert franjas[0]["inicio"].endswith("Z")  # instantes siempre en UTC


def test_pista_inexistente_devuelve_un_problema(cliente, manana):
    respuesta = cliente.get("/v1/pistas/no-existe/franjas", params={"fecha": manana.isoformat()})
    assert respuesta.status_code == 404
    assert respuesta.json()["codigo"] == "PISTA_NO_ENCONTRADA"


def test_parametros_no_validos(cliente):
    respuesta = cliente.get("/v1/pistas", params={"por_pagina": 500})
    assert respuesta.status_code == 422
    problema = respuesta.json()
    assert problema["codigo"] == "ERROR_VALIDACION"
    assert problema["errores"][0]["campo"] == "por_pagina"


NUEVA = {"id": "tenis-2", "nombre": "Tenis 2", "deporte": "tenis", "precio_hora": {"centimos": 750}}


def test_solo_un_administrador_crea_pistas(cliente):
    respuesta = cliente.post("/v1/pistas", json=NUEVA, headers={"X-Usuario-Id": "ana"})
    assert respuesta.status_code == 403
    assert respuesta.json()["codigo"] == "PROHIBIDO"


def test_alta_devuelve_201_y_location(cliente):
    respuesta = cliente.post("/v1/pistas", json=NUEVA, headers=ADMIN)
    assert respuesta.status_code == 201
    assert respuesta.headers["Location"] == "/v1/pistas/tenis-2"
    assert cliente.get(respuesta.headers["Location"]).json()["precio_hora"]["centimos"] == 750


def test_alta_duplicada(cliente):
    cliente.post("/v1/pistas", json=NUEVA, headers=ADMIN)
    respuesta = cliente.post("/v1/pistas", json=NUEVA, headers=ADMIN)
    assert respuesta.status_code == 409
    assert respuesta.json()["codigo"] == "PISTA_DUPLICADA"
