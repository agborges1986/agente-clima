# Deployment del Agente de Clima a Google Cloud

Este documento describe cómo deployar el agente de clima a Google Cloud Platform usando Terraform y Vertex AI Agent Engine.

## 📋 Prerrequisitos

Antes de comenzar, asegúrate de tener:

1. **Cuenta de Google Cloud**
   - Proyecto creado en [Google Cloud Console](https://console.cloud.google.com/)
   - Billing habilitado en el proyecto

2. **Herramientas instaladas**
   - [gcloud CLI](https://cloud.google.com/sdk/docs/install) (>= 450.0.0)
   - [Terraform](https://www.terraform.io/downloads) (>= 1.0)
   - Git Bash o terminal Unix-compatible (Windows users)

3. **API Key de Google Gemini**
   - Obtén tu API key en [Google AI Studio](https://aistudio.google.com/app/apikey)

## 🚀 Configuración Inicial

### 1. Autenticar con Google Cloud

```bash
# Autenticar tu cuenta
gcloud auth login

# Autenticar para Application Default Credentials (usado por Terraform)
gcloud auth application-default login

# Configurar el proyecto
gcloud config set project YOUR_PROJECT_ID
```

### 2. Configurar Variables de Terraform

```bash
# Navegar al directorio de terraform
cd terraform

# Copiar el template de variables
cp terraform.tfvars.example terraform.tfvars

# Editar terraform.tfvars con tus valores
# Usa tu editor favorito (nano, vim, code, etc.)
nano terraform.tfvars
```

Completa los valores en `terraform.tfvars`:

```hcl
project_id     = "tu-proyecto-gcp"
google_api_key = "AIzaSy..."  # Tu API key de Gemini
```

### 3. Empaquetar el Código del Agente

```bash
# Ejecutar script de empaquetado
./package_source.sh
```

Este script creará `dist/agent_source.tar.gz` con el código del agente.

## 📦 Deployment

### 1. Inicializar Terraform

```bash
terraform init
```

Esto descarga los providers necesarios de Google Cloud.

### 2. Ver el Plan de Cambios

```bash
terraform plan
```

Revisa los recursos que Terraform creará:
- ✓ APIs habilitadas (Vertex AI, IAM, Logging, etc.)
- ✓ Service Account
- ✓ Roles IAM
- ✓ GCS Bucket para logs
- ✓ Vertex AI Reasoning Engine

### 3. Aplicar la Infraestructura

```bash
terraform apply
```

Escribe `yes` cuando se te solicite confirmar.

**Tiempo estimado:** 5-10 minutos

### 4. Ver los Outputs

```bash
terraform output
```

Verás información como:
- ID del Reasoning Engine
- Email del Service Account
- Nombre del bucket de logs

## ✅ Verificación

### Opción 1: Usar gcloud CLI

```bash
# Ver el Reasoning Engine
gcloud ai reasoning-engines list --region=us-central1

# Ver detalles
gcloud ai reasoning-engines describe REASONING_ENGINE_ID --region=us-central1
```

### Opción 2: Python SDK

Crea un archivo `test_deployment.py`:

```python
from google.cloud import aiplatform

# Configurar proyecto y región
aiplatform.init(project="YOUR_PROJECT_ID", location="us-central1")

# Obtener el Reasoning Engine (usa el ID del output de Terraform)
reasoning_engine = aiplatform.ReasoningEngine(
    reasoning_engine_name="projects/PROJECT_ID/locations/us-central1/reasoningEngines/ENGINE_ID"
)

# Ejecutar query
response = reasoning_engine.query(
    query_text="¿Qué temperatura hace en Madrid?"
)

print(response)
```

Ejecutar:

```bash
pip install google-cloud-aiplatform
python test_deployment.py
```

### Opción 3: Ver Logs en Cloud Logging

```bash
# Ver logs del agente
gcloud logging read "resource.type=aiplatform.googleapis.com/ReasoningEngine" \
  --limit=50 \
  --format=json
```

## 🔄 Actualizar el Agente

Cuando modifiques el código del agente:

```bash
# 1. Modificar archivos en app/
# (agent.py, agent_engine_app.py, etc.)

# 2. Re-empaquetar
./package_source.sh

# 3. Aplicar cambios
terraform apply
```

**Nota:** Por el `lifecycle.ignore_changes` en `service.tf`, necesitas usar `terraform taint` para forzar actualización:

```bash
terraform taint google_vertex_ai_reasoning_engine.agente_clima
terraform apply
```

## 🗑️ Limpieza (Destroy)

Para eliminar todos los recursos:

```bash
terraform destroy
```

Confirma escribiendo `yes`.

**Advertencia:** Esto eliminará:
- El Reasoning Engine
- El bucket de logs (con todos los logs)
- El Service Account
- Las configuraciones de IAM

## 📊 Costos Estimados

| Recurso | Costo Aproximado |
|---------|------------------|
| Vertex AI Reasoning Engine (1 instancia mín) | ~$36/mes |
| Cloud Logging (primeros 50 GB gratis) | $0 - $0.50/mes |
| Cloud Storage (logs) | ~$0.10/mes |
| **Total Estimado** | **~$36-40/mes** |

💡 **Tip:** Para reducir costos en desarrollo, configura `min_instances = 0` en `terraform.tfvars`.

## 🔒 Seguridad

### Proteger Credenciales

1. **Nunca commitear `terraform.tfvars`** (ya está en `.gitignore`)
2. **Usar Secret Manager para producción:**

```hcl
# En vez de pasar google_api_key directamente,
# usa Secret Manager:
data "google_secret_manager_secret_version" "api_key" {
  secret = "google-api-key"
}
```

3. **Limitar permisos del Service Account** según necesidades

### Acceso al Agente

Por defecto, el Reasoning Engine **no expone un endpoint HTTP público**. Se accede mediante:

1. **SDK de Python** (`google-cloud-aiplatform`)
2. **REST API con autenticación** OAuth 2.0
3. **Cloud Run proxy** (para exponer vía HTTP público)

## 🐛 Troubleshooting

### Error: APIs no habilitadas

```
Error: Error enabling service: googleapi: Error 403
```

**Solución:** Habilita APIs manualmente:

```bash
gcloud services enable aiplatform.googleapis.com
gcloud services enable iam.googleapis.com
```

### Error: Permisos insuficientes

```
Error: Error creating Service Account
```

**Solución:** Tu cuenta necesita roles:
- `roles/resourcemanager.projectIamAdmin`
- `roles/iam.serviceAccountAdmin`

```bash
gcloud projects add-iam-policy-binding PROJECT_ID \
  --member="user:YOUR_EMAIL" \
  --role="roles/resourcemanager.projectIamAdmin"
```

### Error: source_archive no encontrado

```
Error: filebase64: file not found
```

**Solución:** Ejecuta `./package_source.sh` primero.

### Reasoning Engine no responde

1. Verifica logs:
   ```bash
   gcloud logging read "resource.type=aiplatform.googleapis.com/ReasoningEngine" --limit=10
   ```

2. Verifica que la API key de Gemini sea válida
3. Revisa que el bucket de logs tenga permisos correctos

## 📚 Recursos Adicionales

- [Vertex AI Agent Engine Docs](https://cloud.google.com/vertex-ai/docs/reasoning-engine)
- [Google ADK Documentation](https://github.com/google/google-adk)
- [Terraform Google Provider](https://registry.terraform.io/providers/hashicorp/google/latest/docs)
- [Google Cloud Pricing Calculator](https://cloud.google.com/products/calculator)

## 🤝 Soporte

Si encuentras problemas:

1. Revisa los logs de Cloud Logging
2. Verifica la sección Troubleshooting arriba
3. Consulta la documentación oficial de Vertex AI

---

**¡Listo para deployar! 🚀**
