# Variables for Terraform configuration

variable "project_id" {
  type        = string
  description = "ID del proyecto de Google Cloud donde se deployará el agente"
}

variable "region" {
  type        = string
  description = "Región de Google Cloud para deployment"
  default     = "us-central1"
}

variable "google_api_key" {
  type        = string
  description = "API Key de Google Gemini para el agente"
  sensitive   = true
}

variable "min_instances" {
  type        = number
  description = "Número mínimo de instancias del agente"
  default     = 1
}

variable "max_instances" {
  type        = number
  description = "Número máximo de instancias del agente"
  default     = 10
}

variable "cpu" {
  type        = string
  description = "CPUs por instancia"
  default     = "2"
}

variable "memory" {
  type        = string
  description = "Memoria por instancia"
  default     = "4Gi"
}
