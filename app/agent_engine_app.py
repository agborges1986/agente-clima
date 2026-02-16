"""
Entrypoint para Vertex AI Agent Engine.

Este módulo expone el agente de clima para ser deployado en Agent Engine.
Agent Engine buscará el objeto 'agent_engine' definido aquí y lo usará
como el agente principal.
"""

import os
from app.agent import app as adk_app

# Configurar API key desde variable de entorno
# Terraform la inyectará como variable de entorno en el deployment
if "GOOGLE_API_KEY" not in os.environ:
    raise ValueError(
        "GOOGLE_API_KEY environment variable must be set. "
        "This should be configured in Terraform."
    )

# El objeto 'agent_engine' es lo que Agent Engine espera encontrar
# Debe ser un objeto App de ADK
agent_engine = adk_app

# Variables de configuración opcionales
LOGS_BUCKET_NAME = os.environ.get("LOGS_BUCKET_NAME", "")

print(f"✓ Agente de Clima inicializado para Agent Engine")
print(f"  API Key configurada: {'✓' if os.environ.get('GOOGLE_API_KEY') else '✗'}")
print(f"  Logs bucket: {LOGS_BUCKET_NAME or 'no configurado'}")
