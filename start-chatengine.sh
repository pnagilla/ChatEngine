#!/bin/bash

echo "=========================================="
echo "ChatEngine Startup Script"
echo "=========================================="
echo ""

# Check if Docker is running
if ! docker info > /dev/null 2>&1; then
    echo "❌ ERROR: Docker is not running!"
    echo ""
    echo "Please start Docker Desktop first:"
    echo "1. Open Docker Desktop from Applications"
    echo "2. Wait for it to fully start (whale icon in menu bar)"
    echo "3. Run this script again"
    echo ""
    exit 1
fi

echo "✅ Docker is running"
echo ""

# Navigate to project directory
cd /Users/prashanth/Desktop/ChatEngine

# Start backend services
echo "Starting backend services..."
docker-compose up -d

echo ""
echo "Waiting for services to initialize (30 seconds)..."
sleep 30

echo ""
echo "Checking service status..."
docker-compose ps

echo ""
echo "=========================================="
echo "ChatEngine is starting up!"
echo "=========================================="
echo ""
echo "Frontend: http://localhost:5173"
echo "Backend API: http://localhost:8000"
echo ""
echo "Demo Login Credentials:"
echo "  Email: demo@example.com"
echo "  Password: demopassword"
echo ""
echo "Testing backend health..."
echo ""

# Test if API Gateway is responding
if curl -s http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ Backend is ready!"
else
    echo "⚠️  Backend may still be initializing..."
    echo "   Wait a few more seconds and try accessing http://localhost:5173"
fi

echo ""
echo "=========================================="
echo "You can now open http://localhost:5173 in your browser"
echo "=========================================="
echo ""
echo "To view logs: docker-compose logs -f"
echo "To stop: docker-compose down"
echo ""
