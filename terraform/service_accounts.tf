# Service Account for the Weather Agent

resource "google_service_account" "app_sa" {
  account_id   = "${local.project_name}-app"
  display_name = "Agente de Clima Application Service Account"
  description  = "Service account for weather agent runtime execution"
  project      = var.project_id
}
