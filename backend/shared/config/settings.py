"""
Application settings and configuration management.
"""
from typing import Optional, List
from pydantic_settings import BaseSettings
from pydantic import validator
from functools import lru_cache
import json


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""

    # Application
    APP_NAME: str = "Chat Engine"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False
    ENVIRONMENT: str = "development"

    # API
    API_V1_PREFIX: str = "/api/v1"
    ALLOWED_ORIGINS: Optional[str] = None  # Primary CORS origins env var
    BACKEND_CORS_ORIGINS: List[str] = ["http://localhost:3000", "http://localhost:5173"]

    # Security
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 15
    REFRESH_TOKEN_EXPIRE_DAYS: int = 7

    @validator('BACKEND_CORS_ORIGINS', pre=True, always=True)
    def parse_cors_origins(cls, v, values):
        """Parse CORS origins from ALLOWED_ORIGINS or BACKEND_CORS_ORIGINS"""
        # Check if ALLOWED_ORIGINS is set in environment (takes priority)
        import os
        allowed_origins_env = os.getenv('ALLOWED_ORIGINS')

        # DEBUG: Print all environment variables related to CORS
        print(f"DEBUG: Checking CORS configuration...")
        print(f"DEBUG: ALLOWED_ORIGINS env var: {allowed_origins_env}")
        print(f"DEBUG: BACKEND_CORS_ORIGINS value: {v}")
        print(f"DEBUG: Type of v: {type(v)}")

        if allowed_origins_env:
            print(f"Using ALLOWED_ORIGINS from environment: {allowed_origins_env}")
            v = allowed_origins_env
        else:
            print(f"WARNING: ALLOWED_ORIGINS not found in environment! Using default value.")

        if isinstance(v, str):
            # Remove any whitespace and hidden characters
            v = v.strip().replace('\n', '').replace('\r', '').replace('\t', '')

            # If it starts with [ it's JSON array format
            if v.startswith('['):
                try:
                    return json.loads(v)
                except json.JSONDecodeError as e:
                    # JSON parsing failed, try to extract URL manually
                    print(f"JSON parse failed, attempting manual extraction")
                    print(f"Error: {e}")
                    print(f"Value: {repr(v)}")
                    # Try to extract URL between quotes
                    import re
                    urls = re.findall(r'https?://[^"\]]+', v)
                    if urls:
                        print(f"Extracted URLs: {urls}")
                        return urls
                    # If extraction fails, fall back to plain URL
                    cleaned = v.strip('[]"\'')
                    return [cleaned] if cleaned else ["http://localhost:3000"]

            # Otherwise treat as comma-separated or single URL
            if ',' in v:
                result = [origin.strip() for origin in v.split(',') if origin.strip()]
                print(f"DEBUG: Parsed comma-separated origins: {result}")
                return result
            else:
                # Single URL - wrap in list
                result = [v]
                print(f"DEBUG: Single origin wrapped in list: {result}")
                return result

        print(f"DEBUG: Final CORS origins: {v}")
        return v

    @validator('SECRET_KEY')
    def validate_secret_key(cls, v, values):
        """Ensure secret key is changed in production"""
        if values.get('ENVIRONMENT') == 'production' and v == "your-secret-key-change-in-production":
            raise ValueError("SECRET_KEY must be changed in production!")
        if len(v) < 32:
            raise ValueError("SECRET_KEY must be at least 32 characters!")
        return v

    # Database
    DATABASE_URL: str = "postgresql+asyncpg://chatengine:chatengine@localhost:5432/chatengine"
    POSTGRES_HOST: str = "localhost"
    POSTGRES_PORT: int = 5432
    POSTGRES_USER: str = "chatengine"
    POSTGRES_PASSWORD: str = "chatengine"
    POSTGRES_DB: str = "chatengine"

    # Redis
    REDIS_URL: str = "redis://localhost:6379/0"
    REDIS_HOST: str = "localhost"
    REDIS_PORT: int = 6379
    REDIS_DB: int = 0
    REDIS_PASSWORD: Optional[str] = None

    # Object Storage (MinIO/S3)
    S3_ENDPOINT: str = "http://localhost:9000"
    S3_ACCESS_KEY: str = "minioadmin"
    S3_SECRET_KEY: str = "minioadmin"
    S3_BUCKET_NAME: str = "chatengine-files"
    S3_REGION: str = "us-east-1"
    USE_S3: bool = False

    # Rate Limiting
    RATE_LIMIT_PER_MINUTE: int = 100
    RATE_LIMIT_BURST: int = 20

    # File Upload
    MAX_UPLOAD_SIZE: int = 52428800  # 50MB
    ALLOWED_FILE_TYPES: List[str] = [
        "image/png", "image/jpeg", "image/gif", "image/webp",
        "application/pdf", "text/plain", "text/markdown",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        "application/msword"
    ]

    # Model Configuration
    DEFAULT_MODEL: str = "llama3.3-70b"
    OLLAMA_BASE_URL: str = "http://localhost:11434"
    VLLM_BASE_URL: str = "http://localhost:8000"

    # Cloud AI Configuration
    USE_CLOUD_AI: bool = False
    CLOUD_AI_PROVIDER: str = "mock"  # Options: mock, groq, openai, anthropic
    GROQ_API_KEY: Optional[str] = None
    OPENAI_API_KEY: Optional[str] = None
    ANTHROPIC_API_KEY: Optional[str] = None

    # Model mappings for cloud providers
    GROQ_DEFAULT_MODEL: str = "llama-3.3-70b-versatile"
    OPENAI_DEFAULT_MODEL: str = "gpt-4o-mini"
    ANTHROPIC_DEFAULT_MODEL: str = "claude-3-5-sonnet-20241022"

    # WebSocket
    WS_HEARTBEAT_INTERVAL: int = 30
    WS_MESSAGE_QUEUE_SIZE: int = 100

    # Logging
    LOG_LEVEL: str = "INFO"
    LOG_FORMAT: str = "json"

    class Config:
        env_file = ".env"
        case_sensitive = True


@lru_cache()
def get_settings() -> Settings:
    """Get cached settings instance."""
    return Settings()


settings = get_settings()
