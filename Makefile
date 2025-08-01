.PHONY: build run test clean deploy help

# Default target
help:
	@echo "Available commands:"
	@echo "  build   - Build the Docker image"
	@echo "  run     - Run the service locally"
	@echo "  test    - Run tests against the service"
	@echo "  clean   - Clean up Docker images"
	@echo "  deploy  - Deploy to Google Cloud Run"
	@echo "  help    - Show this help message"

# Build the Docker image
build:
	@echo "🏗️ Building Docker image..."
	docker build -t python-executor .

# Run the service locally
run: build
	@echo "🚀 Running service locally..."
	docker run -p 8080:8080 python-executor

# Run tests
test:
	@echo "🧪 Running tests..."
	python3 test_service.py

# Clean up Docker images
clean:
	@echo "🧹 Cleaning up Docker images..."
	docker rmi python-executor 2>/dev/null || true

# Deploy to Google Cloud Run
deploy:
	@echo "🚀 Deploying to Google Cloud Run..."
	@echo "Please run: ./deploy.sh YOUR_PROJECT_ID [REGION]"
	@echo "Or on Windows: deploy.bat YOUR_PROJECT_ID [REGION]"

# Development mode (without Docker)
dev:
	@echo "🔧 Running in development mode..."
	pip3 install -r requirements.txt
	python3 app.py

# Quick test with curl
quick-test:
	@echo "⚡ Quick test with curl..."
	@echo "Testing health endpoint..."
	curl -s http://localhost:8080/health | python3 -m json.tool
	@echo ""
	@echo "Testing script execution..."
	curl -s -X POST http://localhost:8080/execute \
		-H "Content-Type: application/json" \
		-d '{"script": "def main(): return {\"test\": \"passed\"}"}' | python3 -m json.tool 