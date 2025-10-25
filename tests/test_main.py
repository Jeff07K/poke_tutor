import pytest
from fastapi.testclient import TestClient
from main import app
from database import SessionLocal, engine, Base

client = TestClient(app)

# Configuración de base de datos de prueba
@pytest.fixture(scope="function")
def test_db():
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    yield db
    db.close()
    Base.metadata.drop_all(bind=engine)

def test_read_root():
    response = client.get("/")
    assert response.status_code == 200
    assert "message" in response.json()

def test_listar_manhwas():
    response = client.get("/manhwas/")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_buscar_manhwa_por_titulo():
    response = client.get("/manhwas/buscar/Solo")
    assert response.status_code == 200
    data = response.json()
    assert isinstance(data, list)
    if data:
        assert "Solo" in data[0]["titulo"]

def test_filtrar_manhwas_por_genero():
    response = client.get("/manhwas/filtrar/?genero=Acción")
    assert response.status_code == 200
    assert isinstance(response.json(), list)

def test_obtener_manhwa_inexistente():
    response = client.get("/manhwas/9999")
    assert response.status_code == 404

def test_analisis_popularidad():
    response = client.get("/analisis/popularidad")
    assert response.status_code == 200
    assert "analisis_popularidad" in response.json()

def test_analisis_traducciones():
    response = client.get("/analisis/traducciones")
    assert response.status_code == 200
    assert "analisis_traducciones" in response.json()