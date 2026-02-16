# 🔄 Cómo Cambiar entre Gemini y Claude

Este proyecto está configurado para usar **Google Gemini** por defecto, pero incluye todo el código necesario (comentado) para usar **Claude (Anthropic)** en su lugar.

## 📋 Pasos para Cambiar de Gemini a Claude

### 1️⃣ Actualizar Dependencias

Edita [pyproject.toml](pyproject.toml):

```toml
dependencies = [
    # "google-genai>=0.2.0",      # ← Comentar estas dos líneas
    # "google-adk>=0.1.0",        # ←
    "anthropic>=0.40.0",          # ← Descomentar esta línea
    "fastapi>=0.100.0",
    "uvicorn[standard]>=0.22.0",
    "pydantic>=2.0.0",
    "requests>=2.31.0",
]
```

Luego instala:
```bash
uv pip install -e .
# O: pip install -e .
```

### 2️⃣ Actualizar [app/agent.py](app/agent.py)

**Comentar las líneas de Gemini (líneas 10-12):**
```python
# from google.adk.agents import Agent
# from google.adk.apps import App
# from google.adk.models import Gemini
```

**Descomentar las líneas de Claude (líneas 14-16):**
```python
import os
from anthropic import Anthropic
```

**Comentar la sección de configuración de Gemini (líneas ~115-140):**
Busca la sección que empieza con:
```python
# CONFIGURACIÓN CON GOOGLE GEMINI (ACTUAL)
```
Y comenta todo el bloque hasta antes de la línea:
```python
# ALTERNATIVA: CONFIGURACIÓN CON CLAUDE (ANTHROPIC) - COMENTADO
```

**Descomentar toda la sección de Claude (líneas ~145-230):**
Descomenta todo el bloque que está después de:
```python
# ALTERNATIVA: CONFIGURACIÓN CON CLAUDE (ANTHROPIC) - COMENTADO
```

### 3️⃣ Actualizar [app/fast_api_app.py](app/fast_api_app.py)

**Comentar los imports de Google (líneas 12-13):**
```python
# from google.adk.sessions import InMemorySessionStore
# from agent import app as adk_app
```

**Descomentar los imports y clases de Claude (líneas 15-44):**
Descomenta todo el bloque que empieza con:
```python
# ALTERNATIVA: Para usar con Claude (descomentar si usas Claude)
```

**Actualizar la llamada al agente (línea ~131):**
Cambia:
```python
response = adk_app.run(query=request.message, session=session)
```
Por:
```python
response = claude_agent.run(query=request.message, session=session)
```

### 4️⃣ Configurar API Key

```bash
# Obtén tu API key en: https://console.anthropic.com/settings/keys
export ANTHROPIC_API_KEY="tu-api-key-de-anthropic"

# En Windows PowerShell:
$env:ANTHROPIC_API_KEY="tu-api-key-de-anthropic"
```

O edita el archivo `.env`:
```bash
cp .env.example .env
# Edita .env y descomenta/agrega:
ANTHROPIC_API_KEY=sk-ant-api03-...
```

### 5️⃣ Actualizar [app/test_simple.py](app/test_simple.py) (Opcional)

**Comentar las líneas de Google (líneas ~27-29):**
```python
# from google.adk.sessions import InMemorySessionStore
# session_store = InMemorySessionStore()
# session = session_store.get_or_create_session("test-session")
```

**Descomentar las líneas de Claude (líneas ~36-40):**
```python
class SimpleSession:
    def __init__(self, session_id):
        self.session_id = session_id
        self.messages = []
session = SimpleSession("test-session")
```

### 6️⃣ Probar

```bash
cd app
python test_simple.py
```

O iniciar el servidor:
```bash
make run
# O: cd app && python fast_api_app.py
```

---

## 🔙 Pasos para Volver a Gemini

Simplemente revierte los cambios:

1. En `pyproject.toml`: Comenta `anthropic`, descomenta `google-genai` y `google-adk`
2. En `app/agent.py`: Comenta el bloque de Claude, descomenta el bloque de Gemini
3. En `app/fast_api_app.py`: Comenta imports de Claude, descomenta imports de Google
4. Configura `GOOGLE_API_KEY` o usa `gcloud auth application-default login`

---

## ⚡ Script Rápido (Avanzado)

Puedes crear un script para cambiar automáticamente:

```bash
# switch-to-claude.sh
sed -i 's/^from google.adk/#from google.adk/g' app/agent.py
sed -i 's/^# from anthropic/from anthropic/g' app/agent.py
# ... más comandos sed ...
```

Pero es más seguro hacerlo manualmente la primera vez para entender los cambios.

---

## 📊 Comparación

| Característica | Gemini | Claude |
|----------------|--------|--------|
| Framework | Google ADK | SDK Anthropic |
| Configuración | API Key o gcloud | Solo API Key |
| Modelo | gemini-2.0-flash-exp | claude-3-5-sonnet-20241022 |
| Tool Calling | Vía ADK | Nativo |
| Sesiones | InMemorySessionStore (ADK) | Custom Session class |
| Costo aproximado | Variable | ~$3/M tokens input |

---

## 💡 Recomendación

Para proyectos en producción, considera usar **variables de entorno** para cambiar entre modelos sin modificar el código:

```python
# Ejemplo de código flexible (no incluido por defecto)
MODEL_PROVIDER = os.getenv("MODEL_PROVIDER", "gemini")  # "gemini" o "claude"

if MODEL_PROVIDER == "claude":
    # Inicializar Claude
    pass
else:
    # Inicializar Gemini
    pass
```

Esto requeriría reestructurar el código pero haría el cambio más dinámico.
