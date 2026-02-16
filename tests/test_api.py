"""
Tests para los endpoints de FastAPI.
"""

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client():
    """Fixture para crear un cliente de prueba."""
    from app.fast_api_app import fastapi_app
    return TestClient(fastapi_app)


def test_root_endpoint(client):
    """Test del endpoint raíz."""
    response = client.get("/")

    assert response.status_code == 200
    data = response.json()
    assert "nombre" in data
    assert data["nombre"] == "Agente de Clima"
    assert "version" in data


def test_health_endpoint(client):
    """Test del endpoint de salud."""
    response = client.get("/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["service"] == "agente-clima"


def test_chat_endpoint_basic(client):
    """Test básico del endpoint de chat."""
    response = client.post(
        "/chat",
        json={
            "message": "Hola, ¿qué temperatura hace en Madrid?",
            "session_id": "test-123"
        }
    )

    assert response.status_code == 200
    data = response.json()
    assert "response" in data
    assert "session_id" in data
    assert data["session_id"] == "test-123"
    # La respuesta debe contener información del clima
    assert len(data["response"]) > 0


def test_chat_endpoint_sin_session_id(client):
    """Test del endpoint de chat sin session_id (debe usar 'default')."""
    response = client.post(
        "/chat",
        json={
            "message": "¿Clima en Barcelona?"
        }
    )

    assert response.status_code == 200
    data = response.json()
    assert data["session_id"] == "default"


def test_chat_endpoint_mensaje_invalido(client):
    """Test con mensaje vacío."""
    response = client.post(
        "/chat",
        json={
            "message": "",
            "session_id": "test-456"
        }
    )

    # Debería procesarse aunque el mensaje esté vacío
    # (el agente podría responder con algo como "¿En qué puedo ayudarte?")
    assert response.status_code == 200


def test_delete_session(client):
    """Test para eliminar una sesión."""
    # Primero crear una sesión
    client.post(
        "/chat",
        json={
            "message": "Hola",
            "session_id": "test-delete"
        }
    )

    # Luego eliminarla
    response = client.delete("/session/test-delete")

    assert response.status_code == 200
    data = response.json()
    assert "mensaje" in data.get("message", "").lower() or "message" in data


def test_list_sessions(client):
    """Test para listar sesiones."""
    response = client.get("/sessions")

    assert response.status_code == 200
    data = response.json()
    # Debe retornar alguna información sobre sesiones
    assert isinstance(data, dict)


def test_chat_endpoint_conversacion_multiple(client):
    """Test de múltiples mensajes en la misma sesión."""
    session_id = "test-conversation"

    # Primer mensaje
    response1 = client.post(
        "/chat",
        json={
            "message": "¿Qué temperatura hace en París?",
            "session_id": session_id
        }
    )
    assert response1.status_code == 200

    # Segundo mensaje en la misma sesión
    response2 = client.post(
        "/chat",
        json={
            "message": "¿Y en Londres?",
            "session_id": session_id
        }
    )
    assert response2.status_code == 200
    data2 = response2.json()

    # Debe mantener el contexto de la conversación
    assert data2["session_id"] == session_id
    assert len(data2["response"]) > 0
