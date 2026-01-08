.PHONY: help install start stop restart logs clean test

help:
	@echo "Chat Engine - Available Commands"
	@echo "================================="
	@echo "make install    - Install dependencies"
	@echo "make start      - Start all services"
	@echo "make stop       - Stop all services"
	@echo "make restart    - Restart all services"
	@echo "make logs       - View logs"
	@echo "make clean      - Clean up containers and volumes"
	@echo "make test       - Run all tests"
	@echo "make migrate    - Run database migrations"
	@echo "make pull-model - Pull default AI model"

install:
	@echo "Installing backend dependencies..."
	cd backend && pip install -r requirements.txt
	@echo "Installing frontend dependencies..."
	cd frontend && npm install

start:
	@echo "Starting all services..."
	docker-compose up -d
	@echo "Services started! Access at:"
	@echo "- Frontend: http://localhost:5173"
	@echo "- API: http://localhost:8000"
	@echo "- API Docs: http://localhost:8000/docs"

stop:
	@echo "Stopping all services..."
	docker-compose down

restart:
	@echo "Restarting all services..."
	docker-compose restart

logs:
	docker-compose logs -f

clean:
	@echo "Cleaning up..."
	docker-compose down -v
	@echo "Cleaned!"

test:
	@echo "Running backend tests..."
	cd backend && pytest
	@echo "Running frontend tests..."
	cd frontend && npm run test

migrate:
	@echo "Running database migrations..."
	docker-compose exec api-gateway alembic upgrade head

pull-model:
	@echo "Pulling default AI model (this may take a while)..."
	docker-compose exec ollama ollama pull llama3.3:70b
	@echo "Model pulled successfully!"

dev-backend:
	cd backend && uvicorn backend.services.api_gateway.main:app --reload

dev-frontend:
	cd frontend && npm run dev
