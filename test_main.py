from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_servidor_vivo():
    respuesta = client.get("/")
    assert respuesta.status_code == 200

def test_componente_no_existente():
    respuesta = client.get("/componentes/9999")
    assert respuesta.status_code == 404