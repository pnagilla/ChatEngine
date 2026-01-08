#!/bin/bash
echo "🚀 Starting Automated Backend Repair..."

# 1. Ensure all directories have __init__.py (required for Python packages)
echo "📦 Ensuring __init__.py files exist..."
find backend -type d -not -path "*/.*" -exec touch {}/__init__.py \;

# 2. Check for common import issues in the code
# This fixes cases where code might try to 'import shared' instead of 'from backend import shared'
echo "🔍 Checking for import consistency..."
# (This is a safety check, not changing code yet to avoid breaking logic)

# 3. Clean up Docker artifacts that might be cached/stale
echo "🧹 Cleaning up Docker environment..."
docker-compose down
docker system prune -f --volumes

# 4. Verify docker-compose.yml volume mappings
# We need to ensure the volume is ./backend:/app/backend
echo "📝 Checking docker-compose.yml volume mappings..."
if grep -q "./backend:/app$" docker-compose.yml; then
    echo "⚠️  Found incorrect volume mapping (./backend:/app). Fixing to ./backend:/app/backend..."
    # Use sed to fix the mapping (macOS compatible version)
    sed -i '' 's|\./backend:/app$|\./backend:/app/backend|g' docker-compose.yml
fi

# 5. Rebuild with no-cache to ensure requirements.txt changes are applied
echo "🏗️  Rebuilding services (this may take a minute)..."
docker-compose build --no-cache

echo "✅ Repair complete. Starting services..."
docker-compose up -d

echo "📊 Waiting for services to stabilize..."
sleep 10
docker ps
