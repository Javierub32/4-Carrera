from fastapi.testclient import TestClient

from app.main import app


def test_live():
    # Sin «with»: no se ejecuta el lifespan, así que no hace falta RabbitMQ
    respuesta = TestClient(app).get("/health/live")
    assert respuesta.status_code == 200
    assert respuesta.json() == {"status": "ok"}
