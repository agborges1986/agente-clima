# 🌤️ Agente de Clima

Agente de IA conversacional que consulta el clima en tiempo real de cualquier localidad del mundo.

## 🎯 Características

- 🌍 **Cobertura global**: Consulta el clima de cualquier ciudad del mundo
- 🤖 **IA conversacional**: Usa Google Gemini para entender solicitudes en lenguaje natural
- 🔄 **Flexible**: Incluye código (comentado) para cambiar a Claude si lo prefieres - [Ver cómo](SWITCH_MODEL.md)
- 🔧 **API gratuita**: Usa Open-Meteo API (sin necesidad de API key para clima)
- 📊 **Información completa**: Temperatura, humedad, viento y condiciones meteorológicas
- 💬 **Múltiples sesiones**: Soporta conversaciones con múltiples usuarios simultáneamente
- 🚀 **API REST**: Fácil integración con cualquier cliente HTTP

## 🏗️ Arquitectura

```
Usuario → HTTP Request → FastAPI → Agente (Google Gemini) → Open-Meteo API
                           ↓                    ↓
                      (Servidor)          (Tool Calling)
                                               ↓
                                         Respuesta en
                                      Lenguaje Natural
```

## 📋 Requisitos Previos

- Python 3.10 o superior
- Cuenta de Google Cloud (para usar Gemini API) o API Key de Google AI
  - **Alternativa**: Puedes usar Claude (Anthropic) - [Ver cómo cambiar](SWITCH_MODEL.md)
- `uv` o `pip` para gestión de paquetes

## 🚀 Instalación

### Opción 1: Con `uv` (recomendado)

```bash
# Instalar dependencias
uv pip install -r pyproject.toml

# O instalar en modo desarrollo
uv pip install -e ".[dev]"
```

### Opción 2: Con `pip`

```bash
# Crear entorno virtual
python -m venv .venv
source .venv/bin/activate  # En Windows: .venv\Scripts\activate

# Instalar dependencias
pip install -e .
```

## ⚙️ Configuración

### 1. Configurar credenciales de Google Cloud

Tienes dos opciones:

**Opción A: Usar gcloud CLI (recomendado para desarrollo local)**

```bash
gcloud auth application-default login
```

**Opción B: Usar API Key**

```bash
export GOOGLE_API_KEY="tu-api-key-aqui"
```

**Para obtener una API key:**
1. Ve a [Google AI Studio](https://aistudio.google.com/app/apikey)
2. Crea una nueva API key
3. Guárdala de forma segura

**En Windows PowerShell:**
```powershell
$env:GOOGLE_API_KEY="tu-api-key-aqui"
```

**O crea un archivo `.env`:**
```bash
cp .env.example .env
# Edita .env y agrega tu API key
```

> 💡 **¿Prefieres usar Claude?** Ve a [SWITCH_MODEL.md](SWITCH_MODEL.md) para instrucciones detalladas

## 🎮 Uso

### Iniciar el servidor

```bash
cd app
python fast_api_app.py
```

El servidor estará disponible en: `http://localhost:8000`

### Probar con curl

```bash
# Consultar el clima de una ciudad
curl -X POST http://localhost:8000/chat \
     -H "Content-Type: application/json" \
     -d '{"message": "¿Qué temperatura hace en Barcelona?"}'

# Con session_id personalizado
curl -X POST http://localhost:8000/chat \
     -H "Content-Type: application/json" \
     -d '{
       "message": "¿Cómo está el clima en Buenos Aires?",
       "session_id": "usuario123"
     }'
```

### Probar interactivamente

Abre en tu navegador: `http://localhost:8000/docs`

Verás la documentación interactiva de Swagger donde puedes probar todos los endpoints.

## 📡 Endpoints de la API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| GET | `/` | Información de la API |
| GET | `/health` | Estado del servicio |
| POST | `/chat` | Enviar mensaje al agente |
| DELETE | `/session/{session_id}` | Eliminar sesión específica |
| GET | `/sessions` | Listar sesiones activas |

### Ejemplo de Response

```json
{
  "response": "🌍 Barcelona, España\n\n🌡️ Temperatura: 18.5°C\n💧 Humedad: 65%\n💨 Viento: 12 km/h\n☁️ Condiciones: parcialmente nublado ⛅",
  "session_id": "usuario123"
}
```

## 🧪 Ejemplos de Uso

### Desde Python

```python
import requests

response = requests.post(
    "http://localhost:8000/chat",
    json={
        "message": "¿Qué temperatura hace en Madrid?",
        "session_id": "mi_sesion"
    }
)

print(response.json()["response"])
```

### Desde JavaScript

```javascript
fetch('http://localhost:8000/chat', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({
    message: '¿Cómo está el clima en Ciudad de México?',
    session_id: 'usuario123'
  })
})
.then(res => res.json())
.then(data => console.log(data.response));
```

## 📂 Estructura del Proyecto

```
agente-clima/
├── app/
│   ├── agent.py           # Lógica del agente y tool de clima
│   └── fast_api_app.py    # Servidor FastAPI
├── tests/                 # Tests unitarios e integración
├── deployment/            # Configuración de deployment
├── pyproject.toml         # Configuración del proyecto
├── README.md              # Este archivo
└── .gitignore            # Archivos ignorados por git
```

## 🔧 Personalización

### Agregar más herramientas al agente

Edita `app/agent.py` y agrega nuevas funciones:

```python
def obtener_pronostico_semanal(localidad: str) -> str:
    """Obtiene el pronóstico de 7 días."""
    # Tu implementación aquí
    pass

# Agregar a las tools del agente
root_agent = Agent(
    name="agente_clima",
    model=Gemini(model="gemini-2.0-flash-exp"),
    instruction="...",
    tools=[obtener_temperatura, obtener_pronostico_semanal],  # <-- Nueva tool
)
```

### Cambiar el modelo de IA

En `app/agent.py`:

```python
root_agent = Agent(
    name="agente_clima",
    model=Gemini(
        model="gemini-1.5-pro",  # Modelo más potente
        # o "gemini-2.0-flash-exp" para más velocidad
    ),
    # ...
)
```

## 🚢 Deployment

### Opcion 1: Google Cloud - Vertex AI Agent Engine (Recomendado)

Vertex AI Agent Engine es la plataforma de Google para hospedar agentes de IA en produccion.

**Metodo rapido (Python SDK):**

```bash
# 1. Autenticar
gcloud auth login
gcloud auth application-default login

# 2. Configurar variables
export GOOGLE_CLOUD_PROJECT="tu-proyecto-id"
export GOOGLE_CLOUD_REGION="us-central1"
export GOOGLE_API_KEY="tu-api-key-de-gemini"

# 3. Instalar dependencias
pip install google-cloud-aiplatform google-adk google-genai requests

# 4. Deployar
python deploy_to_agent_engine.py
```

**Metodo con Terraform (infraestructura completa):**

```bash
cd terraform
cp terraform.tfvars.example terraform.tfvars
# Editar terraform.tfvars con tu project_id y google_api_key
./package_source.sh
terraform init
terraform plan
terraform apply
```

Para guia detallada ver [README_DEPLOYMENT.md](README_DEPLOYMENT.md).

### Opcion 2: Docker

```dockerfile
# Dockerfile
FROM python:3.11-slim

WORKDIR /app
COPY . .

RUN pip install -e .

CMD ["python", "app/fast_api_app.py"]
```

```bash
docker build -t agente-clima .
docker run -p 8000:8000 -e GOOGLE_API_KEY="tu-key" agente-clima
```

### Opcion 3: Google Cloud Run

```bash
gcloud run deploy agente-clima \
    --source . \
    --platform managed \
    --region us-central1 \
    --allow-unauthenticated \
    --set-env-vars GOOGLE_API_KEY="tu-key"
```

## 🧪 Testing

```bash
# Instalar dependencias de desarrollo
uv pip install -e ".[dev]"

# Ejecutar tests
pytest

# Con cobertura
pytest --cov=app tests/
```

## 🐛 Solución de Problemas

### Error: "No module named 'google.adk'"

```bash
pip install google-adk
```

### Error: "Authentication failed"

Asegúrate de haber configurado las credenciales:

```bash
gcloud auth application-default login
```

O establecer la variable de entorno:

```bash
export GOOGLE_API_KEY="tu-api-key"
```

### Error: "Connection timeout" al consultar clima

Verifica tu conexión a internet. La API de Open-Meteo debe ser accesible.

## 📝 Licencia

MIT

## 🤝 Contribuciones

¡Las contribuciones son bienvenidas! Por favor:

1. Fork el proyecto
2. Crea una rama para tu feature (`git checkout -b feature/nueva-funcionalidad`)
3. Commit tus cambios (`git commit -m 'Agregar nueva funcionalidad'`)
4. Push a la rama (`git push origin feature/nueva-funcionalidad`)
5. Abre un Pull Request

## 📚 Recursos

- [Google ADK Documentation](https://github.com/google/adk-python)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)
- [Open-Meteo API](https://open-meteo.com/)
- [Google AI Studio](https://aistudio.google.com/)

## 🎓 Aprendizaje

Este proyecto es ideal para aprender:

- ✅ Cómo crear agentes de IA con tool calling
- ✅ Integración de APIs externas con agentes
- ✅ Creación de APIs REST con FastAPI
- ✅ Gestión de sesiones en aplicaciones conversacionales
- ✅ Deployment de servicios de IA en la nube

---

¿Preguntas? Abre un issue en el repositorio.
