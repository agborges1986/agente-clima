# Vertex AI Reasoning Engine (Agent Engine) Deployment

resource "google_vertex_ai_reasoning_engine" "agente_clima" {
  display_name = "Agente de Clima"
  description  = "Weather agent using Google Gemini and Open-Meteo API"
  region       = var.region
  project      = var.project_id

  spec {
    agent_framework = "google-adk"  # Usar ADK framework
    service_account = google_service_account.app_sa.email

    deployment_spec {
      min_instances         = var.min_instances
      max_instances         = var.max_instances
      container_concurrency = 9

      resource_limits = {
        cpu    = var.cpu
        memory = var.memory
      }

      # Variables de entorno
      env {
        name  = "GOOGLE_API_KEY"
        value = var.google_api_key
      }
      env {
        name  = "LOGS_BUCKET_NAME"
        value = google_storage_bucket.logs_bucket.name
      }
      env {
        name  = "OTEL_INSTRUMENTATION_GENAI_CAPTURE_MESSAGE_CONTENT"
        value = "true"
      }
      env {
        name  = "GOOGLE_CLOUD_AGENT_ENGINE_ENABLE_TELEMETRY"
        value = "true"
      }
    }

    source_code_spec {
      inline_source {
        source_archive = filebase64("${path.module}/dist/agent_source.tar.gz")
      }

      python_spec {
        entrypoint_module = "app.agent_engine_app"
        entrypoint_object = "agent_engine"
        requirements_file = "app/requirements.txt"
        version           = "3.12"
      }
    }
  }

  # Ignorar cambios en source_code_spec para permitir updates manuales
  lifecycle {
    ignore_changes = [
      spec[0].source_code_spec,
    ]
  }

  depends_on = [
    google_project_service.required_services,
    google_project_iam_member.app_sa_roles,
    google_storage_bucket.logs_bucket
  ]
}
