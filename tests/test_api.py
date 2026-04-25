"""
Tests de integración para la Notes API.
Requieren el stack levantado: docker compose up -d
Correr con: pytest tests/ -v
"""

import pytest
import httpx

BASE_URL = "http://localhost/api"


@pytest.fixture(autouse=True)
def client():
    return httpx.Client(base_url=BASE_URL, timeout=10.0)


# Test 1: Health check
def test_health_returns_200(client):
    response = client.get("/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["db"] == "connected"


# Test 2: Integración con DB — crear y leer una nota
def test_create_and_read_note(client):
    payload = {"title": "Test DB", "content": "Verificando escritura en PostgreSQL"}
    create_resp = client.post("/notes", json=payload)
    assert create_resp.status_code == 201
    note = create_resp.json()
    assert note["id"] is not None
    assert note["title"] == payload["title"]

    get_resp = client.get(f"/notes/{note['id']}")
    assert get_resp.status_code == 200
    assert get_resp.json()["content"] == payload["content"]

    # Cleanup
    client.delete(f"/notes/{note['id']}")


# Test 3: Flujo end-to-end — crear, listar, verificar presencia, eliminar
def test_end_to_end_flow(client):
    # Crear
    payload = {"title": "E2E Test", "content": "Flujo completo front → API → DB"}
    create_resp = client.post("/notes", json=payload)
    assert create_resp.status_code == 201
    note_id = create_resp.json()["id"]

    # Verificar que aparece en el listado
    list_resp = client.get("/notes")
    assert list_resp.status_code == 200
    ids = [n["id"] for n in list_resp.json()]
    assert note_id in ids

    # Eliminar
    del_resp = client.delete(f"/notes/{note_id}")
    assert del_resp.status_code == 204

    # Verificar que ya no existe
    get_resp = client.get(f"/notes/{note_id}")
    assert get_resp.status_code == 404
