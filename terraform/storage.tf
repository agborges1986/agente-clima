# GCS Bucket for Telemetry Logs

resource "google_storage_bucket" "logs_bucket" {
  name          = "${var.project_id}-${local.project_name}-logs"
  location      = var.region
  project       = var.project_id
  force_destroy = true

  uniform_bucket_level_access = true

  labels = {
    app = local.app_name
    env = "production"
  }

  depends_on = [google_project_service.required_services]
}
