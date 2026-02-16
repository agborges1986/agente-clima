.PHONY: help install dev run test lint clean

# Variables
PYTHON := python
UV := uv
PORT := 8000

help:  ## Mostrar esta ayuda
	@echo "Comandos disponibles:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}'

install:  ## Instalar dependencias de producción
	@echo "📦 Instalando dependencias..."
	$(UV) pip install -e .

dev:  ## Instalar dependencias de desarrollo
	@echo "🔧 Instalando dependencias de desarrollo..."
	$(UV) pip install -e ".[dev]"

run:  ## Ejecutar el servidor localmente
	@echo "🚀 Iniciando servidor en http://localhost:$(PORT)..."
	cd app && $(PYTHON) fast_api_app.py

test:  ## Ejecutar tests
	@echo "🧪 Ejecutando tests..."
	pytest tests/ -v

test-cov:  ## Ejecutar tests con cobertura
	@echo "🧪 Ejecutando tests con cobertura..."
	pytest tests/ --cov=app --cov-report=html --cov-report=term

lint:  ## Ejecutar linter (ruff)
	@echo "🔍 Ejecutando linter..."
	ruff check app/ tests/

lint-fix:  ## Corregir problemas de linting automáticamente
	@echo "🔧 Corrigiendo problemas de linting..."
	ruff check --fix app/ tests/

format:  ## Formatear código
	@echo "✨ Formateando código..."
	ruff format app/ tests/

clean:  ## Limpiar archivos temporales
	@echo "🧹 Limpiando archivos temporales..."
	find . -type d -name "__pycache__" -exec rm -rf {} + 2>/dev/null || true
	find . -type f -name "*.pyc" -delete
	find . -type f -name "*.pyo" -delete
	find . -type d -name "*.egg-info" -exec rm -rf {} + 2>/dev/null || true
	rm -rf build/ dist/ .pytest_cache/ .coverage htmlcov/

demo:  ## Hacer una consulta de prueba al agente
	@echo "🌤️  Consultando el clima en Madrid..."
	@curl -X POST http://localhost:$(PORT)/chat \
		-H "Content-Type: application/json" \
		-d '{"message": "¿Qué temperatura hace en Madrid?"}' \
		2>/dev/null | python -m json.tool

docker-build:  ## Construir imagen Docker
	@echo "🐳 Construyendo imagen Docker..."
	docker build -t agente-clima:latest .

docker-run:  ## Ejecutar contenedor Docker
	@echo "🐳 Ejecutando contenedor Docker..."
	docker run -p $(PORT):$(PORT) \
		-e GOOGLE_API_KEY=$${GOOGLE_API_KEY} \
		agente-clima:latest

setup:  ## Configuración inicial completa
	@echo "🎉 Configuración inicial..."
	@echo "1️⃣  Instalando dependencias..."
	$(MAKE) install
	@echo "2️⃣  Verificando credenciales de Google Cloud..."
	@gcloud auth application-default print-access-token > /dev/null 2>&1 || \
		echo "⚠️  Ejecuta: gcloud auth application-default login"
	@echo "✅ Configuración completa. Ejecuta 'make run' para iniciar el servidor."
