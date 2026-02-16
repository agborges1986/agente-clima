#!/usr/bin/env python3
"""
Deploy Agente de Clima to Google Cloud Vertex AI Agent Engine.

This script deploys the weather agent using the Vertex AI Python SDK,
which is the most reliable method for Agent Engine deployments.

Prerequisites:
  1. Install dependencies:
     pip install google-cloud-aiplatform google-adk google-genai requests

  2. Authenticate with Google Cloud:
     gcloud auth login
     gcloud auth application-default login

  3. Set environment variables:
     export GOOGLE_CLOUD_PROJECT="your-project-id"
     export GOOGLE_CLOUD_REGION="us-central1"
     export GOOGLE_API_KEY="your-gemini-api-key"

Usage:
  python deploy_to_agent_engine.py
"""

import os
import sys


def main():
    project_id = os.environ.get("GOOGLE_CLOUD_PROJECT")
    region = os.environ.get("GOOGLE_CLOUD_REGION", "us-central1")
    google_api_key = os.environ.get("GOOGLE_API_KEY")

    if not project_id:
        print("Error: GOOGLE_CLOUD_PROJECT environment variable is required.")
        print("  export GOOGLE_CLOUD_PROJECT='your-project-id'")
        sys.exit(1)

    if not google_api_key:
        print("Error: GOOGLE_API_KEY environment variable is required.")
        print("  Get one at: https://aistudio.google.com/app/apikey")
        sys.exit(1)

    print(f"Project:  {project_id}")
    print(f"Region:   {region}")
    print(f"API Key:  {google_api_key[:10]}...")
    print()

    # Import here so missing deps give a clear error above
    from google.cloud import aiplatform

    # Initialize Vertex AI
    aiplatform.init(project=project_id, location=region)

    print("Deploying agent to Vertex AI Agent Engine...")
    print("This may take several minutes.")
    print()

    # Import the ADK app
    sys.path.insert(0, os.path.dirname(__file__))
    from app.agent import app as adk_app

    # Deploy using the ReasoningEngine.create method
    reasoning_engine = aiplatform.reasoning_engines.ReasoningEngine.create(
        reasoning_engine=adk_app,
        display_name="Agente de Clima",
        description="Weather agent using Google Gemini and Open-Meteo API",
        requirements=[
            "google-genai>=0.2.0",
            "google-adk>=0.1.0",
            "requests>=2.31.0",
        ],
        extra_packages=[],
        env_vars={
            "GOOGLE_API_KEY": google_api_key,
        },
    )

    print()
    print("=" * 60)
    print("Deployment successful!")
    print("=" * 60)
    print(f"Resource name: {reasoning_engine.resource_name}")
    print()
    print("To test your deployed agent:")
    print()
    print("  from google.cloud import aiplatform")
    print(f'  aiplatform.init(project="{project_id}", location="{region}")')
    print(f'  engine = aiplatform.reasoning_engines.ReasoningEngine("{reasoning_engine.resource_name}")')
    print('  response = engine.query(input="Que temperatura hace en Madrid?")')
    print("  print(response)")
    print()
    print("To list deployed engines:")
    print(f"  gcloud ai reasoning-engines list --region={region}")
    print()

    return reasoning_engine


if __name__ == "__main__":
    main()
