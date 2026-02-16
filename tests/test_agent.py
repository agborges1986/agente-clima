"""
Tests unitarios para el agente de clima.
"""

import pytest
from unittest.mock import patch, Mock


def test_obtener_temperatura_madrid():
    """Test para obtener temperatura de Madrid."""
    from app.agent import obtener_temperatura

    resultado = obtener_temperatura("Madrid", "ES")

    assert "Madrid" in resultado
    assert "°C" in resultado
    assert "Temperatura" in resultado or "temperatura" in resultado.lower()


def test_obtener_temperatura_localidad_invalida():
    """Test para localidad que no existe."""
    from app.agent import obtener_temperatura

    resultado = obtener_temperatura("CiudadInventada123", "XX")

    assert "❌" in resultado or "error" in resultado.lower()


@patch('requests.get')
def test_obtener_temperatura_con_mock(mock_get):
    """Test con mock de la API."""
    from app.agent import obtener_temperatura

    # Mock de la respuesta de geocoding
    mock_geo_response = Mock()
    mock_geo_response.json.return_value = {
        "results": [{
            "latitude": 40.4168,
            "longitude": -3.7038,
            "name": "Madrid",
            "country": "España"
        }]
    }
    mock_geo_response.raise_for_status = Mock()

    # Mock de la respuesta de clima
    mock_weather_response = Mock()
    mock_weather_response.json.return_value = {
        "current": {
            "temperature_2m": 20.5,
            "relative_humidity_2m": 60,
            "wind_speed_10m": 10.0,
            "weather_code": 0
        }
    }
    mock_weather_response.raise_for_status = Mock()

    # Configurar el mock para retornar diferentes respuestas
    mock_get.side_effect = [mock_geo_response, mock_weather_response]

    resultado = obtener_temperatura("Madrid", "ES")

    assert "Madrid" in resultado
    assert "20.5°C" in resultado
    assert "60%" in resultado
    assert mock_get.call_count == 2


def test_agente_initialization():
    """Test para verificar que el agente se inicializa correctamente."""
    from app.agent import root_agent, app

    assert root_agent is not None
    assert root_agent.name == "agente_clima"
    assert app is not None
    assert len(root_agent.tools) > 0  # Debe tener al menos la herramienta de temperatura
