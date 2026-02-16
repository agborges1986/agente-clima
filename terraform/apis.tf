# Enable required Google Cloud APIs

locals {
  required_apis = [
    "aiplatform.googleapis.com",              # Vertex AI (Agent Engine)
    "iam.googleapis.com",                     # Identity & Access Management
    "cloudresourcemanager.googleapis.com",    # Resource Manager
    "logging.googleapis.com",                 # Cloud Logging
    "cloudtrace.googleapis.com",              # Cloud Trace (telemetría)
    "serviceusage.googleapis.com",            # Service Usage API
  ]
}

resource "google_project_service" "required_services" {
  for_each = toset(local.required_apis)

  project            = var.project_id
  service            = each.value
  disable_on_destroy = false
}
