#!/bin/bash

# Chat Engine Quick Start Script
# This script sets up and starts the Chat Engine application

set -e

echo "=================================="
echo "Chat Engine - Quick Start"
echo "=================================="
echo ""

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo -e "${RED}Error: Docker is not running. Please start Docker and try again.${NC}"
    exit 1
fi

echo -e "${GREEN}✓ Docker is running${NC}"

# Check if docker-compose is available
if ! command -v docker-compose &> /dev/null; then
    echo -e "${RED}Error: docker-compose is not installed.${NC}"
    exit 1
fi

echo -e "${GREEN}✓ docker-compose is available${NC}"
echo ""

# Create .env files if they don't exist
if [ ! -f backend/.env ]; then
    echo -e "${YELLOW}Creating backend .env file...${NC}"
    cp backend/.env.example backend/.env
fi

if [ ! -f frontend/.env ]; then
    echo -e "${YELLOW}Creating frontend .env file...${NC}"
    cp frontend/.env.example frontend/.env
fi

echo -e "${GREEN}✓ Environment files ready${NC}"
echo ""

# Start services
echo -e "${YELLOW}Starting all services...${NC}"
docker-compose up -d

echo ""
echo -e "${GREEN}✓ Services started${NC}"
echo ""

# Wait for PostgreSQL to be ready
echo -e "${YELLOW}Waiting for PostgreSQL to be ready...${NC}"
sleep 10

# Run migrations
echo -e "${YELLOW}Running database migrations...${NC}"
docker-compose run --rm -w /app/backend api-gateway alembic upgrade head

echo ""
echo -e "${GREEN}✓ Database migrations complete${NC}"
echo ""

# Pull AI model (optional, commented out as it's large)
echo -e "${YELLOW}Note: You'll need to pull an AI model manually:${NC}"
echo -e "  ${YELLOW}docker-compose exec ollama ollama pull llama3.3:70b${NC}"
echo -e "  ${YELLOW}or try a smaller model:${NC}"
echo -e "  ${YELLOW}docker-compose exec ollama ollama pull phi3${NC}"
echo ""

# Display access information
echo "=================================="
echo -e "${GREEN}Chat Engine is ready!${NC}"
echo "=================================="
echo ""
echo "Access the application at:"
echo -e "  ${GREEN}Frontend:  http://localhost:5173${NC}"
echo -e "  ${GREEN}API:       http://localhost:8000${NC}"
echo -e "  ${GREEN}API Docs:  http://localhost:8000/docs${NC}"
echo ""
echo "View logs with:"
echo -e "  ${YELLOW}docker-compose logs -f${NC}"
echo ""
echo "Stop services with:"
echo -e "  ${YELLOW}docker-compose down${NC}"
echo ""
echo -e "${GREEN}Happy chatting! 🚀${NC}"
