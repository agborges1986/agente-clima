"""
Agente de Clima - Consulta la temperatura de cualquier localidad.

Este agente usa Google Gemini y la API de Open-Meteo (gratuita, sin necesidad de API key)
para obtener información del clima en tiempo real.

NOTA: También incluye código comentado para usar Claude (Anthropic) como alternativa.
"""

import os
import requests
from typing import Optional
from google.adk.agents import Agent
from google.adk.apps import App
from google.adk.models import Gemini

# ============================================================================
# ALTERNATIVA: Para usar Claude (Anthropic) en lugar de Gemini
# ============================================================================
# import os
# from anthropic import Anthropic
# ============================================================================


def obtener_temperatura(localidad: str, pais: Optional[str] = None) -> str:
    """
    Obtiene la temperatura actual de una localidad.

    Args:
        localidad: Nombre de la ciudad o localidad
        pais: Código del país (opcional, ej: "ES", "AR", "MX")

    Returns:
        str: Descripción del clima actual con temperatura

    Example:
        >>> obtener_temperatura("Madrid", "ES")
        "En Madrid, España la temperatura actual es de 18.5°C con cielo despejado."
    """
    try:
        # 1. Primero obtenemos las coordenadas usando la API de geocoding
        geo_url = "https://geocoding-api.open-meteo.com/v1/search"
        geo_params = {
            "name": localidad,
            "count": 1,
            "language": "es",
            "format": "json"
        }

        # Si se especifica país, agregarlo como filtro
        if pais:
            geo_params["country"] = pais

        geo_response = requests.get(geo_url, params=geo_params, timeout=10)
        geo_response.raise_for_status()
        geo_data = geo_response.json()

        if not geo_data.get("results"):
            return f" No se encontró la localidad '{localidad}'. Verifica el nombre e intenta nuevamente."

        location = geo_data["results"][0]
        lat = location["latitude"]
        lon = location["longitude"]
        nombre_completo = location["name"]
        pais_nombre = location.get("country", "")

        # 2. Ahora obtenemos el clima actual usando las coordenadas
        weather_url = "https://api.open-meteo.com/v1/forecast"
        weather_params = {
            "latitude": lat,
            "longitude": lon,
            "current": "temperature_2m,relative_humidity_2m,weather_code,wind_speed_10m",
            "timezone": "auto"
        }

        weather_response = requests.get(weather_url, params=weather_params, timeout=10)
        weather_response.raise_for_status()
        weather_data = weather_response.json()

        current = weather_data["current"]
        temp = current["temperature_2m"]
        humidity = current["relative_humidity_2m"]
        wind_speed = current["wind_speed_10m"]
        weather_code = current["weather_code"]

        # Mapeo de códigos de clima a descripciones en español
        weather_descriptions = {
            0: "cielo despejado ☀️",
            1: "mayormente despejado 🌤️",
            2: "parcialmente nublado ⛅",
            3: "nublado ☁️",
            45: "niebla 🌫️",
            48: "niebla con escarcha 🌫️",
            51: "llovizna ligera 🌦️",
            53: "llovizna moderada 🌦️",
            55: "llovizna intensa 🌦️",
            61: "lluvia ligera 🌧️",
            63: "lluvia moderada 🌧️",
            65: "lluvia intensa 🌧️",
            71: "nevada ligera ❄️",
            73: "nevada moderada ❄️",
            75: "nevada intensa ❄️",
            95: "tormenta ⛈️",
        }

        descripcion_clima = weather_descriptions.get(weather_code, "condiciones variables 🌡️")

        # Construir respuesta detallada
        resultado = f"""
🌍 **{nombre_completo}, {pais_nombre}**

🌡️ **Temperatura:** {temp}°C
💧 **Humedad:** {humidity}%
💨 **Viento:** {wind_speed} km/h
☁️ **Condiciones:** {descripcion_clima}
        """

        return resultado.strip()

    except requests.exceptions.RequestException as e:
        return f"❌ Error al consultar el clima: {str(e)}"
    except Exception as e:
        return f"❌ Error inesperado: {str(e)}"


# ============================================================================
# CONFIGURACIÓN CON GOOGLE GEMINI (ACTUAL)
# ============================================================================

# Configuración del agente con Gemini
root_agent = Agent(
    name="agente_clima",
    model=Gemini(
        model="gemini-1.5-flash",  # Modelo rápido y eficiente
        api_key=os.environ.get("GOOGLE_API_KEY"),  # Leer API key de variable de entorno
    ),
    instruction="""
    Eres un asistente meteorológico amigable y útil.

    Tu función principal es proporcionar información del clima actual de cualquier localidad
    que el usuario solicite.

    Cuando el usuario te pregunte por el clima:
    1. Identifica la localidad mencionada
    2. Usa la herramienta 'obtener_temperatura' para obtener datos reales
    3. Presenta la información de forma clara y amigable

    Si el usuario no especifica el país y hay ambigüedad (ej: "Valencia" existe en España
    y Venezuela), pregunta para clarificar.

    Siempre responde en español de manera cordial y profesional.
    """,
    tools=[obtener_temperatura],
)

# Crear la aplicación
app = App(
    root_agent=root_agent,
    name="agente_clima",
)


# ============================================================================
# ALTERNATIVA: CONFIGURACIÓN CON CLAUDE (ANTHROPIC) - COMENTADO
# ============================================================================
#
# # Configuración de Claude
# ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY")
# if not ANTHROPIC_API_KEY:
#     raise ValueError(
#         "ANTHROPIC_API_KEY no encontrada. "
#         "Por favor configura tu API key: export ANTHROPIC_API_KEY='tu-api-key'"
#     )
#
# # Cliente de Anthropic
# client = Anthropic(api_key=ANTHROPIC_API_KEY)
#
# # Definición de la herramienta para Claude
# WEATHER_TOOL = {
#     "name": "obtener_temperatura",
#     "description": "Obtiene la temperatura y condiciones meteorológicas actuales de una localidad específica.",
#     "input_schema": {
#         "type": "object",
#         "properties": {
#             "localidad": {
#                 "type": "string",
#                 "description": "Nombre de la ciudad o localidad"
#             },
#             "pais": {
#                 "type": "string",
#                 "description": "Código del país ISO 3166-1 alpha-2 (opcional)"
#             }
#         },
#         "required": ["localidad"]
#     }
# }
#
# # Instrucciones del sistema
# SYSTEM_PROMPT = """
# Eres un asistente meteorológico amigable y útil llamado "Agente de Clima".
#
# Tu función principal es proporcionar información del clima actual de cualquier localidad
# que el usuario solicite.
#
# Cuando el usuario te pregunte por el clima:
# 1. Identifica la localidad mencionada
# 2. Usa la herramienta 'obtener_temperatura' para obtener datos reales
# 3. Presenta la información de forma clara y amigable
#
# Siempre responde en español de manera cordial y profesional.
# """
#
#
# class ClaudeWeatherAgent:
#     """Agente de clima usando Claude de Anthropic."""
#
#     def __init__(self):
#         self.client = client
#         self.tools = [WEATHER_TOOL]
#         self.system_prompt = SYSTEM_PROMPT
#         self.model = "claude-3-5-sonnet-20241022"
#
#     def run(self, query: str, session=None):
#         """Ejecuta el agente con una consulta del usuario."""
#         if session and hasattr(session, 'messages'):
#             messages = session.messages
#         else:
#             messages = []
#
#         messages.append({"role": "user", "content": query})
#
#         response = self.client.messages.create(
#             model=self.model,
#             max_tokens=2048,
#             system=self.system_prompt,
#             tools=self.tools,
#             messages=messages
#         )
#
#         # Procesar tool calls
#         while response.stop_reason == "tool_use":
#             tool_use_block = None
#             for block in response.content:
#                 if block.type == "tool_use":
#                     tool_use_block = block
#                     break
#
#             if not tool_use_block:
#                 break
#
#             tool_result = obtener_temperatura(
#                 localidad=tool_use_block.input.get("localidad"),
#                 pais=tool_use_block.input.get("pais")
#             )
#
#             messages.append({"role": "assistant", "content": response.content})
#             messages.append({
#                 "role": "user",
#                 "content": [{
#                     "type": "tool_result",
#                     "tool_use_id": tool_use_block.id,
#                     "content": tool_result
#                 }]
#             })
#
#             response = self.client.messages.create(
#                 model=self.model,
#                 max_tokens=2048,
#                 system=self.system_prompt,
#                 tools=self.tools,
#                 messages=messages
#             )
#
#         response_text = "".join(block.text for block in response.content if hasattr(block, "text"))
#
#         if session:
#             messages.append({"role": "assistant", "content": response.content})
#             session.messages = messages
#
#         class AgentResponse:
#             def __init__(self, text):
#                 self.text = text
#
#         return AgentResponse(text=response_text)
#
#
# # Crear instancia del agente
# app = ClaudeWeatherAgent()
# ============================================================================
