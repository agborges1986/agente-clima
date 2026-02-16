"""
Servidor FastAPI para el Agente de Clima.

Este servidor expone endpoints HTTP para interactuar con el agente usando Google ADK.
"""

import os
import uuid
from typing import Optional, Dict

# Configurar API key de Google
os.environ["GOOGLE_API_KEY"] = "AIzaSyDY93IiazUt6EYDnBS_F4Fwrn3uPMrrUcY"
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from google.adk.sessions import InMemorySessionService
from google.adk.artifacts import InMemoryArtifactService
from google.adk.memory.in_memory_memory_service import InMemoryMemoryService
from google.adk.runners import Runner
from google.adk.agents.run_config import RunConfig, StreamingMode
from google.genai import types
from agent import app as adk_app

# Crear instancia de FastAPI
fastapi_app = FastAPI(
    title="Agente de Clima API",
    description="API para consultar el clima de cualquier localidad usando Google Gemini",
    version="1.0.0"
)

# Configurar CORS
fastapi_app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Inicializar servicios ADK
session_service = InMemorySessionService()
artifact_service = InMemoryArtifactService()
memory_service = InMemoryMemoryService()

# Diccionario para mantener runners por sesión
runners: Dict[str, Runner] = {}


def get_or_create_runner(session_id: str, user_id: str = "api_user") -> tuple[Runner, str]:
    """Obtiene o crea un runner para una sesión."""
    if session_id not in runners:
        # Crear sesión en el servicio
        session = session_service.create_session_sync(
            user_id=user_id,
            app_name="agente_clima"
        )
        actual_session_id = session.id

        # Crear runner
        runner = Runner(
            app=adk_app,
            session_service=session_service,
            artifact_service=artifact_service,
            memory_service=memory_service,
        )
        runners[session_id] = {
            'runner': runner,
            'session_id': actual_session_id,
            'user_id': user_id
        }

    runner_data = runners[session_id]
    return runner_data['runner'], runner_data['session_id']


class ChatRequest(BaseModel):
    """Modelo para requests de chat."""
    message: str
    session_id: Optional[str] = None


class ChatResponse(BaseModel):
    """Modelo para responses de chat."""
    response: str
    session_id: str


@fastapi_app.get("/")
async def root():
    """Endpoint raíz con información de la API."""
    return {
        "nombre": "Agente de Clima",
        "version": "1.0.0",
        "descripcion": "Consulta el clima de cualquier localidad del mundo",
        "modelo": "Google Gemini 1.5 Flash",
        "endpoints": {
            "/chat": "POST - Enviar mensaje al agente",
            "/health": "GET - Verificar estado del servicio",
            "/sessions": "GET - Listar sesiones activas",
            "/session/{session_id}": "DELETE - Eliminar una sesión",
            "/docs": "GET - Documentación interactiva"
        },
        "ejemplo": {
            "method": "POST",
            "url": "/chat",
            "body": {
                "message": "¿Qué temperatura hace en Madrid?",
                "session_id": "opcional-mi-sesion"
            }
        }
    }


@fastapi_app.get("/health")
async def health():
    """Verificación de salud del servicio."""
    return {
        "status": "ok",
        "service": "agente-clima",
        "modelo": "gemini-1.5-flash",
        "active_sessions": len(runners)
    }


@fastapi_app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Endpoint principal para chatear con el agente.

    Args:
        request: ChatRequest con mensaje y session_id opcional

    Returns:
        ChatResponse con la respuesta del agente
    """
    try:
        # Generar session_id si no se proporciona
        session_id = request.session_id or str(uuid.uuid4())
        user_id = "api_user"

        # Obtener o crear runner y session
        runner, actual_session_id = get_or_create_runner(session_id, user_id)

        # Crear mensaje con formato correcto
        message = types.Content(
            role="user",
            parts=[types.Part.from_text(text=request.message)]
        )

        # Ejecutar el agente
        events = list(
            runner.run(
                new_message=message,
                user_id=user_id,
                session_id=actual_session_id,
                run_config=RunConfig(streaming_mode=StreamingMode.SSE),
            )
        )

        # Extraer respuesta de los eventos
        response_text = ""
        for event in events:
            if event.content and event.content.parts:
                for part in event.content.parts:
                    if part.text:
                        response_text += part.text

        if not response_text:
            response_text = "No pude procesar tu consulta. Por favor intenta de nuevo."

        return ChatResponse(
            response=response_text.strip(),
            session_id=session_id
        )

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Error al procesar el mensaje: {str(e)}"
        )


@fastapi_app.delete("/session/{session_id}")
async def delete_session(session_id: str):
    """Elimina una sesión específica."""
    if session_id in runners:
        del runners[session_id]
        return {"message": f"Sesión {session_id} eliminada correctamente"}
    else:
        raise HTTPException(
            status_code=404,
            detail=f"Sesión {session_id} no encontrada"
        )


@fastapi_app.get("/sessions")
async def list_sessions():
    """Lista todas las sesiones activas."""
    return {
        "active_sessions": len(runners),
        "session_ids": list(runners.keys()),
        "note": "Las sesiones son en memoria y se borran al reiniciar el servidor"
    }


# Configuración para desarrollo local
if __name__ == "__main__":
    import uvicorn

    port = int(os.environ.get("PORT", 8000))

    print(f"""
    ╔══════════════════════════════════════════╗
    ║   🌤️  Agente de Clima - Servidor Activo  ║
    ╚══════════════════════════════════════════╝

    📍 URL: http://localhost:{port}
    📖 Docs: http://localhost:{port}/docs
    🔧 Redoc: http://localhost:{port}/redoc
    🤖 Modelo: Google Gemini 1.5 Flash

    Prueba el agente con curl:

    curl -X POST http://localhost:{port}/chat \\
         -H "Content-Type: application/json" \\
         -d '{{"message": "¿Qué temperatura hace en Barcelona?"}}'

    O abre http://localhost:{port}/docs para probar interactivamente
    """)

    uvicorn.run(
        "fast_api_app:fastapi_app",
        host="0.0.0.0",
        port=port,
        reload=True
    )
