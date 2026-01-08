FROM python:3.11-slim

WORKDIR /app

# Install system dependencies
RUN apt-get update && apt-get install -y \
    gcc \
    postgresql-client \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt /tmp/requirements.txt

# Install Python dependencies
RUN pip install --no-cache-dir -r /tmp/requirements.txt

# Copy application code to /app/backend
COPY . /app/backend

# Set Python path
ENV PYTHONPATH=/app

# Run migrations on startup (will be overridden by docker-compose command)
CMD ["uvicorn", "backend.services.api_gateway.main:app", "--host", "0.0.0.0", "--port", "8000"]
