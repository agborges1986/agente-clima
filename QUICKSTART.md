# 🚀 Guía de Inicio Rápido

## 1️⃣ Instalar Dependencias

```bash
# Entrar al directorio del proyecto
cd agente-clima

# Con uv (recomendado)
uv pip install -e .

# O con pip
pip install -e .
```

## 2️⃣ Configurar Credenciales de Google

**Opción A: Usar gcloud CLI (recomendado)**
```bash
gcloud auth application-default login
```

**Opción B: Usar API Key**
```bash
# Obtén tu API key en: https://aistudio.google.com/app/apikey
export GOOGLE_API_KEY="tu-api-key-aqui"

# En Windows PowerShell:
$env:GOOGLE_API_KEY="tu-api-key-aqui"
```

> 💡 **¿Quieres usar Claude en lugar de Gemini?**  
> Revisa [SWITCH_MODEL.md](SWITCH_MODEL.md) para cambiar el modelo.

## 3️⃣ Probar el Agente (Sin servidor)

```bash
cd app
python test_simple.py
```

Esto ejecutará pruebas directas del agente sin necesidad de servidor.

## 4️⃣ Iniciar el Servidor FastAPI

```bash
# Opción 1: Con Make
make run

# Opción 2: Directamente con Python
cd app
python fast_api_app.py
```

El servidor estará en: **http://localhost:8000**

## 5️⃣ Probar la API

**Con curl:**
```bash
curl -X POST http://localhost:8000/chat \
     -H "Content-Type: application/json" \
     -d '{"message": "¿Qué temperatura hace en Madrid?"}'
```

**Desde el navegador:**
- Documentación interactiva: http://localhost:8000/docs
- Documentación alternativa: http://localhost:8000/redoc

## 6️⃣ Ejemplos de Preguntas

- "¿Qué temperatura hace en Barcelona?"
- "¿Cómo está el clima en Buenos Aires?"
- "Dime el tiempo en Tokio, Japón"
- "¿Hace frío en Oslo?"

## 🧪 Ejecutar Tests

```bash
# Instalar dependencias de desarrollo
uv pip install -e ".[dev]"

# Ejecutar tests
make test

# O directamente con pytest
pytest -v
```

## 🐛 Solución de Problemas

### Error: "No module named 'google.adk'"
```bash
pip install google-genai google-adk
```

### Error: "Authentication failed"
```bash
# Configura credenciales
gcloud auth application-default login
```

### El agente no responde correctamente
- Verifica tu conexión a internet
- Asegúrate de tener créditos en Google Cloud o una API key válida
- Revisa los logs en la consola

## 🔄 Cambiar a Claude (Anthropic)

Si prefieres usar Claude en lugar de Gemini, sigue las instrucciones en [SWITCH_MODEL.md](SWITCH_MODEL.md).

¿Necesitas ayuda? Revisa el [README.md](README.md) completo.
