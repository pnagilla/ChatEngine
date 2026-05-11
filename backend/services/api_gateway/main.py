"""
API Gateway Service - Main entry point for all API requests.
"""
from fastapi import FastAPI, Depends, HTTPException, status, Request, Security
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
import httpx
from typing import Optional
import time
import os

from backend.shared.config.settings import settings
from backend.shared.utils import redis_client, get_logger, decode_token
from backend.shared.schemas.user import (
    Token, UserCreate, UserLogin, UserUpdate, PasswordChange,
    EmailChange, AdminUserUpdate, RefreshTokenRequest
)
from backend.shared.schemas.conversation import ConversationCreate
from backend.shared.schemas.model import ModelRecommendationRequest
from backend.shared.schemas.search import SearchRequest
from backend.shared.middleware.security import SecurityHeadersMiddleware, RateLimitMiddleware

# Initialize logger
logger = get_logger(__name__)

# Security scheme for Swagger UI
security = HTTPBearer()

# Create FastAPI app
app = FastAPI(
    title="Chat Engine API Gateway",
    description="Main API Gateway for Chat Engine microservices",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# Add middleware (IMPORTANT: Order matters! They execute in REVERSE order)
# Last middleware added = First to process the request

# 1. CORS - Must be last (first to execute) to handle preflight requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.BACKEND_CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],  # Include OPTIONS for preflight
    allow_headers=["*"],
    max_age=3600,  # Cache preflight for 1 hour
)

# 2. Rate limiting
app.add_middleware(RateLimitMiddleware, requests_per_minute=60)

# 3. Security headers - First added (last to execute)
app.add_middleware(SecurityHeadersMiddleware)

# Service URLs (in production, use service discovery)
SERVICES = {
    "user": os.getenv("USER_SERVICE_URL", "http://user-service:8001"),
    "conversation": os.getenv("CONVERSATION_SERVICE_URL", "http://conversation-service:8002"),
    "model_router": os.getenv("MODEL_ROUTER_SERVICE_URL", "http://model-router:8003"),
    "inference": os.getenv("INFERENCE_SERVICE_URL", "http://inference-service:8004"),
    "websocket": os.getenv("WEBSOCKET_SERVICE_URL", "http://websocket-service:8005"),
    "file": os.getenv("FILE_SERVICE_URL", "http://file-service:8006"),
    "search": os.getenv("SEARCH_SERVICE_URL", "http://search-service:8007"),
}


@app.on_event("startup")
async def startup():
    """Startup event handler."""
    logger.info("Starting API Gateway")
    await redis_client.connect()


@app.on_event("shutdown")
async def shutdown():
    """Shutdown event handler."""
    logger.info("Shutting down API Gateway")
    await redis_client.disconnect()


# Middleware for logging and rate limiting
@app.middleware("http")
async def add_process_time_header(request: Request, call_next):
    """Add request processing time header."""
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    response.headers["X-Process-Time"] = str(process_time)
    return response


async def verify_token(request: Request) -> Optional[str]:
    """
    Verify JWT token from Authorization header.

    Args:
        request: FastAPI request

    Returns:
        Optional[str]: User ID if valid, None otherwise
    """
    auth_header = request.headers.get("Authorization")
    if not auth_header or not auth_header.startswith("Bearer "):
        return None

    token = auth_header.replace("Bearer ", "")

    try:
        payload = decode_token(token)
        user_id = payload.get("sub")
        return user_id
    except HTTPException:
        return None
    except Exception:
        return None


async def get_current_user(credentials: HTTPAuthorizationCredentials = Security(security)) -> str:
    """
    Dependency to get current user from JWT token.

    Args:
        credentials: HTTP Authorization credentials from Security

    Returns:
        str: User ID

    Raises:
        HTTPException: If token is invalid or user not found
    """
    try:
        payload = decode_token(credentials.credentials)
        user_id = payload.get("sub")
        if not user_id:
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Invalid authentication credentials"
            )
        return user_id
    except HTTPException:
        raise
    except Exception:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid authentication credentials"
        )


async def check_rate_limit(user_id: str, endpoint: str) -> bool:
    """
    Check rate limiting for user.

    Args:
        user_id: User ID
        endpoint: API endpoint

    Returns:
        bool: True if within limits, False otherwise
    """
    key = f"rate_limit:{user_id}:{endpoint}"
    count = await redis_client.incr(key, 1)

    if count == 1:
        await redis_client.expire(key, 60)  # 1 minute window

    return count <= settings.RATE_LIMIT_PER_MINUTE


async def proxy_request(
    service: str,
    path: str,
    method: str = "GET",
    json_data: dict = None,
    params: dict = None,
    headers: dict = None
):
    """
    Proxy request to microservice.

    Args:
        service: Service name
        path: API path
        method: HTTP method
        json_data: JSON payload
        params: Query parameters
        headers: Request headers

    Returns:
        Response from service
    """
    if service not in SERVICES:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Service {service} not found"
        )

    url = f"{SERVICES[service]}{path}"

    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.request(
                method=method,
                url=url,
                json=json_data,
                params=params,
                headers=headers
            )

            return JSONResponse(
                status_code=response.status_code,
                content=response.json() if response.content else {}
            )

    except httpx.RequestError as e:
        logger.error("service_request_failed", service=service, error=str(e))
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Service {service} unavailable"
        )


# Authentication endpoints (proxy to user service)
@app.post(f"{settings.API_V1_PREFIX}/auth/register")
async def register(user_data: UserCreate):
    """Register new user."""
    return await proxy_request("user", "/register", "POST", user_data.model_dump())


@app.post(f"{settings.API_V1_PREFIX}/auth/login")
async def login(credentials: UserLogin):
    """Login user."""
    return await proxy_request("user", "/login", "POST", credentials.model_dump())


@app.post(f"{settings.API_V1_PREFIX}/auth/refresh")
async def refresh_token(body: RefreshTokenRequest):
    """Refresh access token."""
    return await proxy_request("user", "/refresh", "POST", body.model_dump())


@app.post(f"{settings.API_V1_PREFIX}/auth/logout")
async def logout(user_id: str = Depends(get_current_user)):
    """Logout user."""
    return await proxy_request("user", f"/logout?user_id={user_id}", "POST")


# User endpoints
@app.get(f"{settings.API_V1_PREFIX}/user/profile")
async def get_profile(user_id: str = Depends(get_current_user)):
    """Get user profile."""
    return await proxy_request("user", f"/profile?user_id={user_id}", "GET")


@app.put(f"{settings.API_V1_PREFIX}/user/profile")
async def update_profile(
    update_data: UserUpdate,
    user_id: str = Depends(get_current_user)
):
    """Update user profile."""
    return await proxy_request("user", f"/profile?user_id={user_id}", "PUT", update_data.model_dump(exclude_none=True))


@app.post(f"{settings.API_V1_PREFIX}/user/change-password")
async def change_password(
    password_data: PasswordChange,
    user_id: str = Depends(get_current_user)
):
    """Change user password."""
    return await proxy_request("user", f"/change-password?user_id={user_id}", "POST", password_data.model_dump())


@app.post(f"{settings.API_V1_PREFIX}/user/change-email")
async def change_email(
    email_data: EmailChange,
    user_id: str = Depends(get_current_user)
):
    """Change user email."""
    return await proxy_request("user", f"/change-email?user_id={user_id}", "POST", email_data.model_dump())


# Admin user management endpoints
@app.get(f"{settings.API_V1_PREFIX}/admin/users")
async def list_users(
    page: int = 1,
    page_size: int = 20,
    user_id: str = Depends(get_current_user)
):
    """List all users (admin only)."""
    # Note: In production, add role-based access control here
    return await proxy_request("user", f"/users?page={page}&page_size={page_size}", "GET")


@app.get(f"{settings.API_V1_PREFIX}/admin/users/{{target_user_id}}")
async def get_user_by_id(
    target_user_id: str,
    user_id: str = Depends(get_current_user)
):
    """Get user by ID (admin only)."""
    # Note: In production, add role-based access control here
    return await proxy_request("user", f"/users/{target_user_id}", "GET")


@app.put(f"{settings.API_V1_PREFIX}/admin/users/{{target_user_id}}")
async def update_user(
    target_user_id: str,
    update_data: AdminUserUpdate,
    user_id: str = Depends(get_current_user)
):
    """Update user (admin only)."""
    # Note: In production, add role-based access control here
    return await proxy_request("user", f"/users/{target_user_id}", "PUT", update_data.model_dump(exclude_none=True))


@app.delete(f"{settings.API_V1_PREFIX}/admin/users/{{target_user_id}}")
async def delete_user(
    target_user_id: str,
    user_id: str = Depends(get_current_user)
):
    """Delete user (admin only)."""
    # Note: In production, add role-based access control here
    return await proxy_request("user", f"/users/{target_user_id}", "DELETE")


# Conversation endpoints
@app.post(f"{settings.API_V1_PREFIX}/conversations")
async def create_conversation(
    conversation_data: ConversationCreate,
    user_id: str = Depends(get_current_user)
):
    """Create new conversation."""
    return await proxy_request("conversation", f"/conversations?user_id={user_id}", "POST", conversation_data.model_dump())


@app.get(f"{settings.API_V1_PREFIX}/conversations")
async def list_conversations(
    page: int = 1,
    page_size: int = 20,
    user_id: str = Depends(get_current_user)
):
    """List conversations."""
    return await proxy_request("conversation", f"/conversations?user_id={user_id}&page={page}&page_size={page_size}", "GET")


@app.get(f"{settings.API_V1_PREFIX}/conversations/{{conversation_id}}")
async def get_conversation(
    conversation_id: str,
    user_id: str = Depends(get_current_user)
):
    """Get conversation details."""
    return await proxy_request(
        "conversation",
        f"/conversations/{conversation_id}?user_id={user_id}",
        "GET"
    )


@app.put(f"{settings.API_V1_PREFIX}/conversations/{{conversation_id}}")
async def update_conversation(
    conversation_id: str,
    request: Request,
    user_id: str = Depends(get_current_user)
):
    """Update conversation."""
    body = await request.json()
    return await proxy_request(
        "conversation",
        f"/conversations/{conversation_id}?user_id={user_id}",
        "PUT",
        body
    )


@app.delete(f"{settings.API_V1_PREFIX}/conversations/{{conversation_id}}")
async def delete_conversation(
    conversation_id: str,
    user_id: str = Depends(get_current_user)
):
    """Delete conversation."""
    return await proxy_request(
        "conversation",
        f"/conversations/{conversation_id}?user_id={user_id}",
        "DELETE"
    )


# Message endpoints
@app.post(f"{settings.API_V1_PREFIX}/conversations/{{conversation_id}}/messages")
async def create_message(
    conversation_id: str,
    request: Request,
    user_id: str = Depends(get_current_user)
):
    """Create a new message in a conversation."""
    body = await request.json()
    return await proxy_request(
        "conversation",
        f"/conversations/{conversation_id}/messages?user_id={user_id}",
        "POST",
        body
    )


@app.get(f"{settings.API_V1_PREFIX}/conversations/{{conversation_id}}/messages")
async def get_messages(
    conversation_id: str,
    user_id: str = Depends(get_current_user)
):
    """Get messages for a conversation."""
    return await proxy_request(
        "conversation",
        f"/conversations/{conversation_id}/messages?user_id={user_id}",
        "GET"
    )


@app.put(f"{settings.API_V1_PREFIX}/messages/{{message_id}}")
async def update_message(
    message_id: str,
    request: Request,
    user_id: str = Depends(get_current_user)
):
    """Update a message."""
    body = await request.json()
    return await proxy_request(
        "conversation",
        f"/messages/{message_id}?user_id={user_id}",
        "PUT",
        body
    )


@app.delete(f"{settings.API_V1_PREFIX}/messages/{{message_id}}")
async def delete_message(
    message_id: str,
    user_id: str = Depends(get_current_user)
):
    """Delete a message."""
    return await proxy_request(
        "conversation",
        f"/messages/{message_id}?user_id={user_id}",
        "DELETE"
    )


# Model endpoints
@app.get(f"{settings.API_V1_PREFIX}/models")
async def list_models():
    """List available models."""
    return await proxy_request("model_router", "/models", "GET")


@app.post(f"{settings.API_V1_PREFIX}/models/recommend")
async def recommend_model(recommendation_request: ModelRecommendationRequest):
    """Get model recommendation."""
    return await proxy_request("model_router", "/recommend", "POST", recommendation_request.model_dump())


# Inference endpoints (no authentication required for guest mode)
@app.post(f"{settings.API_V1_PREFIX}/inference/generate")
async def generate_response(request: Request):
    """Generate AI response (supports guest mode)."""
    try:
        body = await request.json()
        return await proxy_request("inference", "/generate", "POST", body)
    except Exception as e:
        logger.error("inference_request_failed", error=str(e))
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=str(e)
        )


# File endpoints
@app.post(f"{settings.API_V1_PREFIX}/files/upload")
async def upload_file(request: Request):
    """Upload file."""
    user_id = await verify_token(request)
    if not user_id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED)

    # Note: File upload needs special handling, simplified here
    raise HTTPException(
        status_code=status.HTTP_501_NOT_IMPLEMENTED,
        detail="File upload should be done directly to file service"
    )


# Search endpoints
@app.post(f"{settings.API_V1_PREFIX}/search")
async def search(
    search_request: SearchRequest,
    user_id: str = Depends(get_current_user)
):
    """Perform web search."""
    return await proxy_request("search", "/search", "POST", search_request.model_dump())


@app.get(f"{settings.API_V1_PREFIX}/health")
async def health_check():
    """Health check endpoint."""
    # Check all services
    service_health = {}

    async with httpx.AsyncClient(timeout=5.0) as client:
        for service_name, service_url in SERVICES.items():
            try:
                response = await client.get(f"{service_url}/health")
                service_health[service_name] = response.status_code == 200
            except Exception:
                service_health[service_name] = False

    all_healthy = all(service_health.values())

    return {
        "status": "healthy" if all_healthy else "degraded",
        "service": "api-gateway",
        "services": service_health
    }


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": "Chat Engine API",
        "version": "1.0.0",
        "docs": "/docs"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
