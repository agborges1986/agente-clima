# Copyright 2026 - Agente de Clima
# Terraform configuration for deploying weather agent to Vertex AI Agent Engine

terraform {
  required_version = ">= 1.0"

  required_providers {
    google = {
      source  = "hashicorp/google"
      version = "~> 5.0"
    }
  }

  # Backend local (cambiar a GCS para producción)
  backend "local" {
    path = "terraform.tfstate"
  }
}

provider "google" {
  project = var.project_id
  region  = var.region
}

locals {
  project_name = "agente-clima"
  app_name     = "agente_clima"
}
