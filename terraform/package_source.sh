#!/bin/bash
set -e

echo "==============================================="
echo " Empaquetando código fuente del agente"
echo "==============================================="

# Crear directorio dist si no existe
mkdir -p dist

# Cambiar al directorio padre para incluir app/
cd ..

echo "📦 Creando tarball con código del agente..."
tar -czf terraform/dist/agent_source.tar.gz \
  app/__init__.py \
  app/agent.py \
  app/agent_engine_app.py \
  app/requirements.txt

cd terraform

echo ""
echo "✓ Código empaquetado exitosamente"
echo "  Archivo: dist/agent_source.tar.gz"
echo "  Tamaño: $(du -h dist/agent_source.tar.gz | cut -f1)"
echo ""
echo "Listo para deployar con Terraform!"
echo "==============================================="
