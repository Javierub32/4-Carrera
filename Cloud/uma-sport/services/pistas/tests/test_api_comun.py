from fastapi.testclient import TestClient

from app.main import app

cliente = TestClient(app)


def test_los_errores_siguen_problem_details():
    respuesta = cliente.get("/v1/no-existe")
    assert respuesta.status_code == 404
    assert respuesta.headers["content-type"] == "application/problem+json"
    problema = respuesta.json()
    assert problema["codigo"] == "RECURSO_NO_ENCONTRADO"
    assert problema["status"] == 404
    assert problema["instance"] == "/v1/no-existe"
    assert problema["id_peticion"] == respuesta.headers["X-Request-ID"]


def test_reutiliza_el_id_de_peticion_recibido():
    respuesta = cliente.get("/health/live", headers={"X-Request-ID": "prueba-123"})
    assert respuesta.headers["X-Request-ID"] == "prueba-123"


def test_genera_un_id_si_el_recibido_no_es_valido():
    respuesta = cliente.get("/health/live", headers={"X-Request-ID": "<script>"})
    assert respuesta.headers["X-Request-ID"] != "<script>"
