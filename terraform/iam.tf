# IAM Roles for Service Account

locals {
  app_sa_roles = [
    "roles/aiplatform.user",                    # Usar Vertex AI
    "roles/logging.logWriter",                  # Escribir logs
    "roles/cloudtrace.agent",                   # Telemetría
    "roles/storage.objectAdmin",                # Acceso a GCS bucket de logs
    "roles/serviceusage.serviceUsageConsumer",  # Consumir servicios
  ]
}

resource "google_project_iam_member" "app_sa_roles" {
  for_each = toset(local.app_sa_roles)

  project = var.project_id
  role    = each.value
  member  = "serviceAccount:${google_service_account.app_sa.email}"

  depends_on = [google_service_account.app_sa]
}
