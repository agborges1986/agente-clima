# Terraform Outputs

output "reasoning_engine_id" {
  description = "ID del Reasoning Engine deployado"
  value       = google_vertex_ai_reasoning_engine.agente_clima.id
}

output "reasoning_engine_name" {
  description = "Nombre completo del Reasoning Engine"
  value       = google_vertex_ai_reasoning_engine.agente_clima.name
}

output "service_account_email" {
  description = "Email del Service Account usado por el agente"
  value       = google_service_account.app_sa.email
}

output "logs_bucket_name" {
  description = "Nombre del bucket de logs de telemetría"
  value       = google_storage_bucket.logs_bucket.name
}

output "project_id" {
  description = "ID del proyecto de Google Cloud"
  value       = var.project_id
}

output "region" {
  description = "Región de deployment"
  value       = var.region
}
