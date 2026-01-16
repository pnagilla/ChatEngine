# ChatEngine Security Implementation Guide

Complete security checklist and implementation guide for production deployment.

---

## 🔒 Current Security Status

### ✅ Already Implemented:
- [x] Password hashing (bcrypt)
- [x] JWT token authentication
- [x] Environment variables for secrets
- [x] `.gitignore` for sensitive files
- [x] HTTPS on Vercel/Render (automatic)
- [x] PostgreSQL parameterized queries (SQLAlchemy ORM)

### ⚠️ Needs Implementation:
- [ ] Rate limiting
- [ ] Input validation & sanitization
- [ ] CORS whitelist
- [ ] Security headers
- [ ] Error handling (no info leakage)
- [ ] API key rotation
- [ ] Logging & monitoring
- [ ] SQL injection protection (enhanced)
- [ ] XSS protection

---

## 1. Rate Limiting (CRITICAL)

### Why?
Prevent:
- API abuse
- DDoS attacks
- Groq API quota exhaustion
- Brute force attacks on login

### Implementation:

#### Option A: Using slowapi (Recommended)

**Install dependency:**
```bash
# Add to backend/requirements.txt
slowapi==0.1.9
```

**Add to API Gateway:**
```python
# backend/services/api_gateway/main.py

from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.util import get_remote_address
from slowapi.errors import RateLimitExceeded

# Initialize limiter
limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# Apply to routes
@app.post("/api/v1/auth/login")
@limiter.limit("5/minute")  # 5 login attempts per minute
async def login(request: Request, ...):
    pass

@app.post("/api/v1/conversations")
@limiter.limit("10/minute")  # 10 new chats per minute
async def create_conversation(request: Request, ...):
    pass
```

#### Option B: Using Render's Built-in Rate Limiting

In `render.yaml`, add:
```yaml
services:
  - type: web
    name: chatengine-api-gateway
    # ... existing config
    rateLimits:
      - path: /api/v1/auth/*
        limit: 100
        window: 60s
      - path: /api/v1/*
        limit: 1000
        window: 60s
```

### Recommended Limits:

| Endpoint | Limit | Reason |
|----------|-------|--------|
| `/auth/login` | 5/minute | Prevent brute force |
| `/auth/register` | 3/minute | Prevent spam accounts |
| `/conversations` (POST) | 10/minute | Prevent chat spam |
| `/messages` (GET) | 100/minute | Normal usage |
| WebSocket connections | 10/minute | Prevent connection spam |

---

## 2. Input Validation & Sanitization

### Why?
Prevent:
- SQL injection
- XSS attacks
- Command injection
- Invalid data in database

### Implementation:

**Install validator:**
```bash
# Add to backend/requirements.txt
pydantic[email]==2.5.0
bleach==6.1.0
```

**Create validation schemas:**
```python
# backend/shared/schemas/validators.py

from pydantic import BaseModel, EmailStr, Field, validator
import bleach
import re

class UserRegisterRequest(BaseModel):
    email: EmailStr  # Validates email format
    password: str = Field(..., min_length=8, max_length=128)
    name: str = Field(..., min_length=1, max_length=100)

    @validator('name')
    def sanitize_name(cls, v):
        # Remove HTML tags
        return bleach.clean(v, tags=[], strip=True)

    @validator('password')
    def validate_password_strength(cls, v):
        if not re.search(r'[A-Z]', v):
            raise ValueError('Password must contain uppercase letter')
        if not re.search(r'[a-z]', v):
            raise ValueError('Password must contain lowercase letter')
        if not re.search(r'[0-9]', v):
            raise ValueError('Password must contain number')
        return v

class MessageRequest(BaseModel):
    content: str = Field(..., min_length=1, max_length=10000)
    conversation_id: str

    @validator('content')
    def sanitize_content(cls, v):
        # Allow basic markdown but strip dangerous HTML
        allowed_tags = ['p', 'br', 'strong', 'em', 'code', 'pre']
        return bleach.clean(v, tags=allowed_tags, strip=True)
```

**Use in endpoints:**
```python
@app.post("/auth/register")
async def register(request: UserRegisterRequest):
    # request.email is validated
    # request.password meets requirements
    # request.name is sanitized
    pass
```

---

## 3. CORS Security

### Why?
Prevent unauthorized websites from accessing your API.

### Current Issue:
```python
# Bad - allows all origins
ALLOWED_ORIGINS=["*"]
```

### Secure Implementation:

**In `.env`:**
```bash
# Production - whitelist only your domains
ALLOWED_ORIGINS=["https://chatengine.vercel.app","https://www.chatengine.com"]

# Development
ALLOWED_ORIGINS=["http://localhost:5173","http://localhost:3000"]
```

**In code (backend/shared/config/settings.py):**
```python
from pydantic_settings import BaseSettings
from typing import List

class Settings(BaseSettings):
    ALLOWED_ORIGINS: List[str] = []

    @validator('ALLOWED_ORIGINS', pre=True)
    def parse_cors(cls, v):
        if isinstance(v, str):
            return [origin.strip() for origin in v.split(',')]
        return v

settings = Settings()
```

**In API Gateway:**
```python
from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,  # Whitelist only
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
    max_age=3600,  # Cache preflight requests for 1 hour
)
```

---

## 4. Security Headers

### Why?
Protect against common web vulnerabilities.

### Implementation:

```python
# backend/services/api_gateway/main.py

from fastapi.middleware.trustedhost import TrustedHostMiddleware
from starlette.middleware.sessions import SessionMiddleware

# Add security headers middleware
@app.middleware("http")
async def add_security_headers(request: Request, call_next):
    response = await call_next(request)

    # Prevent clickjacking
    response.headers["X-Frame-Options"] = "DENY"

    # Prevent MIME type sniffing
    response.headers["X-Content-Type-Options"] = "nosniff"

    # XSS protection
    response.headers["X-XSS-Protection"] = "1; mode=block"

    # Strict transport security (HTTPS only)
    response.headers["Strict-Transport-Security"] = "max-age=31536000; includeSubDomains"

    # Content Security Policy
    response.headers["Content-Security-Policy"] = (
        "default-src 'self'; "
        "script-src 'self' 'unsafe-inline' 'unsafe-eval'; "
        "style-src 'self' 'unsafe-inline'; "
        "img-src 'self' data: https:; "
        "connect-src 'self' wss: https:;"
    )

    # Referrer policy
    response.headers["Referrer-Policy"] = "strict-origin-when-cross-origin"

    # Permissions policy
    response.headers["Permissions-Policy"] = "geolocation=(), microphone=(), camera=()"

    return response

# Trust only your domains
app.add_middleware(
    TrustedHostMiddleware,
    allowed_hosts=["chatengine.vercel.app", "*.onrender.com", "localhost"]
)
```

---

## 5. JWT Token Security

### Current Issues:
- Token might be too long-lived
- No token refresh mechanism
- No token revocation

### Secure Implementation:

```python
# backend/services/user_service/auth.py

from datetime import datetime, timedelta
from jose import JWTError, jwt
import secrets

SECRET_KEY = os.getenv("JWT_SECRET_KEY")
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 15  # Short-lived
REFRESH_TOKEN_EXPIRE_DAYS = 7     # Longer-lived

def create_access_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({
        "exp": expire,
        "type": "access",
        "jti": secrets.token_urlsafe(16)  # Unique token ID
    })
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

def create_refresh_token(data: dict):
    to_encode = data.copy()
    expire = datetime.utcnow() + timedelta(days=REFRESH_TOKEN_EXPIRE_DAYS)
    to_encode.update({
        "exp": expire,
        "type": "refresh",
        "jti": secrets.token_urlsafe(16)
    })
    return jwt.encode(to_encode, SECRET_KEY, algorithm=ALGORITHM)

# Store refresh token in database for revocation
class RefreshToken(Base):
    __tablename__ = "refresh_tokens"

    jti = Column(String, primary_key=True)
    user_id = Column(UUID, ForeignKey("users.id"))
    revoked = Column(Boolean, default=False)
    created_at = Column(DateTime, default=datetime.utcnow)
```

**Add refresh endpoint:**
```python
@app.post("/auth/refresh")
async def refresh_token(refresh_token: str):
    try:
        payload = jwt.decode(refresh_token, SECRET_KEY, algorithms=[ALGORITHM])

        # Check if revoked
        token_record = await db.get_refresh_token(payload["jti"])
        if token_record.revoked:
            raise HTTPException(401, "Token revoked")

        # Create new access token
        new_access_token = create_access_token({"user_id": payload["user_id"]})

        return {"access_token": new_access_token}
    except JWTError:
        raise HTTPException(401, "Invalid token")
```

---

## 6. Error Handling (No Info Leakage)

### Current Issue:
Errors might expose:
- Database structure
- File paths
- Stack traces
- API keys in logs

### Secure Implementation:

```python
# backend/shared/exceptions.py

from fastapi import HTTPException, Request
from fastapi.responses import JSONResponse
import logging

logger = logging.getLogger(__name__)

class SecureHTTPException(HTTPException):
    """Custom exception that doesn't leak internal details"""
    pass

@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    # Log full error internally
    logger.error(
        f"Unhandled exception: {exc}",
        exc_info=True,
        extra={
            "path": request.url.path,
            "method": request.method,
            "client": request.client.host
        }
    )

    # Return generic error to user (don't expose details)
    if isinstance(exc, HTTPException):
        return JSONResponse(
            status_code=exc.status_code,
            content={"detail": exc.detail}
        )

    # Generic error for everything else
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )

# Never return sensitive data in errors
@app.post("/auth/login")
async def login(email: str, password: str):
    user = await get_user_by_email(email)

    if not user or not verify_password(password, user.password_hash):
        # Don't say which part failed!
        raise SecureHTTPException(401, "Invalid credentials")

    # Don't say "user not found" vs "wrong password"
    # Both get same message: "Invalid credentials"
```

---

## 7. SQL Injection Protection

### Already Protected:
SQLAlchemy ORM uses parameterized queries automatically.

### Additional Protection:

```python
# Never use raw SQL with user input
# ❌ BAD:
query = f"SELECT * FROM users WHERE email = '{user_email}'"

# ✅ GOOD (SQLAlchemy):
query = select(User).where(User.email == user_email)

# If you must use raw SQL, use parameters:
query = text("SELECT * FROM users WHERE email = :email")
result = await db.execute(query, {"email": user_email})
```

**Input validation:**
```python
from pydantic import validator
import re

class ConversationRequest(BaseModel):
    title: str

    @validator('title')
    def validate_title(cls, v):
        # Only allow alphanumeric and basic punctuation
        if not re.match(r'^[a-zA-Z0-9\s\-_.,!?]+$', v):
            raise ValueError('Invalid characters in title')
        return v
```

---

## 8. XSS Protection

### Frontend Implementation:

```typescript
// frontend/src/utils/sanitize.ts

import DOMPurify from 'dompurify';

export function sanitizeHtml(dirty: string): string {
  return DOMPurify.sanitize(dirty, {
    ALLOWED_TAGS: ['p', 'br', 'strong', 'em', 'code', 'pre', 'a'],
    ALLOWED_ATTR: ['href', 'title']
  });
}

// Use in components:
function MessageBubble({ message }: Props) {
  const cleanContent = sanitizeHtml(message.content);

  return (
    <div dangerouslySetInnerHTML={{ __html: cleanContent }} />
  );
}
```

**Install DOMPurify:**
```bash
cd frontend
npm install dompurify
npm install --save-dev @types/dompurify
```

---

## 9. API Key Security

### Groq API Key Protection:

```python
# backend/shared/config/settings.py

import os
from functools import lru_cache

class Settings(BaseSettings):
    GROQ_API_KEY: str

    @validator('GROQ_API_KEY')
    def validate_api_key(cls, v):
        if not v or v == "your-groq-api-key-here":
            raise ValueError("GROQ_API_KEY not set")
        if not v.startswith("gsk_"):
            raise ValueError("Invalid GROQ_API_KEY format")
        return v

@lru_cache()
def get_settings():
    return Settings()

# Never log API keys
logger.info(f"Using API key: {settings.GROQ_API_KEY[:10]}...")  # Only log prefix
```

### API Key Rotation Strategy:

1. **Create new Groq API key**
2. **Update in Render environment variables**
3. **Test new key works**
4. **Revoke old key**
5. **Repeat monthly**

---

## 10. Logging & Monitoring

### What to Log:

```python
# backend/shared/logging.py

import structlog
import logging

# Configure structured logging
structlog.configure(
    processors=[
        structlog.processors.TimeStamper(fmt="iso"),
        structlog.processors.add_log_level,
        structlog.processors.JSONRenderer()
    ]
)

logger = structlog.get_logger()

# Security events to log:
logger.info("user_login_success", user_id=user.id, ip=request.client.host)
logger.warning("user_login_failed", email=email, ip=request.client.host)
logger.warning("rate_limit_exceeded", ip=request.client.host, endpoint=request.url.path)
logger.error("invalid_token", token_prefix=token[:10], ip=request.client.host)
logger.critical("api_key_invalid", service="groq")
```

### What NOT to Log:

❌ Passwords (even hashed)
❌ Full API keys
❌ JWT tokens
❌ Credit card numbers
❌ Personal data (GDPR)

### Monitoring Setup:

**Option 1: Sentry (Recommended)**
```bash
pip install sentry-sdk[fastapi]
```

```python
import sentry_sdk
from sentry_sdk.integrations.fastapi import FastApiIntegration

sentry_sdk.init(
    dsn=os.getenv("SENTRY_DSN"),
    integrations=[FastApiIntegration()],
    traces_sample_rate=1.0,
    environment="production",
    before_send=lambda event, hint: filter_sensitive_data(event)
)
```

**Option 2: Render's Built-in Logs**
- View in Render dashboard
- Set up log retention
- Configure alerts

---

## Security Checklist for Production

### Before Deployment:

- [ ] All environment variables use strong, unique values
- [ ] JWT_SECRET_KEY is cryptographically random (use `openssl rand -hex 32`)
- [ ] GROQ_API_KEY is active and has usage limits set
- [ ] DATABASE_URL uses SSL (`?sslmode=require`)
- [ ] ALLOWED_ORIGINS only includes your domains
- [ ] No `.env` file committed to Git
- [ ] All secrets in Render/Vercel dashboard, not in code
- [ ] Rate limiting enabled on all public endpoints
- [ ] Error messages don't expose internal details
- [ ] Logging doesn't include sensitive data
- [ ] HTTPS enforced (automatic on Vercel/Render)
- [ ] Security headers configured
- [ ] Input validation on all user inputs
- [ ] SQL injection protection (SQLAlchemy ORM)
- [ ] XSS protection (DOMPurify frontend)
- [ ] CORS properly configured

### After Deployment:

- [ ] Test all security measures
- [ ] Set up monitoring (Sentry or similar)
- [ ] Configure alerts for:
  - Failed login attempts (>5 in 1 minute)
  - Rate limit violations
  - 500 errors
  - Groq API quota warnings
- [ ] Create incident response plan
- [ ] Schedule security reviews (monthly)
- [ ] Plan API key rotation (monthly)

---

## Testing Security

### 1. Test Rate Limiting:
```bash
# Send 10 login requests rapidly
for i in {1..10}; do
  curl -X POST https://your-api.onrender.com/api/v1/auth/login \
    -H "Content-Type: application/json" \
    -d '{"email":"test@test.com","password":"wrong"}'
done

# Should get 429 Too Many Requests after 5th attempt
```

### 2. Test CORS:
```bash
# Should be rejected (wrong origin)
curl -X POST https://your-api.onrender.com/api/v1/conversations \
  -H "Origin: https://evil-site.com" \
  -H "Content-Type: application/json"
```

### 3. Test SQL Injection:
```bash
# Should be safely handled
curl -X POST https://your-api.onrender.com/api/v1/auth/login \
  -d '{"email":"admin@test.com OR 1=1--","password":"test"}'
```

### 4. Test XSS:
```javascript
// Try sending malicious message
const malicious = "<script>alert('XSS')</script>";
// Should be sanitized and not execute
```

---

## Quick Wins (Implement First)

Priority order:

1. **Rate Limiting** (15 min) - Prevents abuse immediately
2. **CORS Whitelist** (5 min) - Basic protection
3. **Security Headers** (10 min) - Multiple protections at once
4. **Error Handling** (20 min) - Prevents info leakage
5. **Input Validation** (30 min) - Prevents injection attacks
6. **Logging** (15 min) - Visibility into attacks
7. **Monitoring** (30 min) - Alerting for issues

Total time: ~2 hours for solid security foundation

---

## Resources

- OWASP Top 10: https://owasp.org/www-project-top-ten/
- FastAPI Security: https://fastapi.tiangolo.com/tutorial/security/
- JWT Best Practices: https://tools.ietf.org/html/rfc8725
- CORS Explained: https://developer.mozilla.org/en-US/docs/Web/HTTP/CORS

---

**Last Updated**: January 2026
