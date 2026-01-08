# ChatEngine API Documentation

## 🔗 Interactive API Documentation

### Swagger UI (Recommended)
**URL:** http://localhost:8000/docs

The Swagger UI provides:
- Interactive API testing
- Request/Response schemas
- Authentication support
- Try-it-out functionality for all endpoints

### ReDoc
**URL:** http://localhost:8000/redoc

Alternative documentation with a cleaner reading experience.

---

## 📍 Base URLs

- **API Gateway:** http://localhost:8000
- **API Prefix:** `/api/v1`
- **WebSocket:** ws://localhost:8005/ws/chat

---

## 🔐 Authentication

All protected endpoints require a Bearer token in the Authorization header:

```
Authorization: Bearer <your_jwt_token>
```

### Getting a Token

1. **Register:** POST `/api/v1/auth/register`
2. **Login:** POST `/api/v1/auth/login`
3. Use the returned `access_token` in subsequent requests

---

## 📚 API Endpoints

### 🔑 Authentication Endpoints

#### 1. Register User
- **URL:** `POST /api/v1/auth/register`
- **Auth:** None
- **Schema:** `UserCreate`
```json
{
  "email": "user@example.com",
  "password": "SecurePassword123!",
  "full_name": "John Doe"
}
```

#### 2. Login
- **URL:** `POST /api/v1/auth/login`
- **Auth:** None
- **Schema:** `UserLogin`
```json
{
  "email": "user@example.com",
  "password": "SecurePassword123!"
}
```

#### 3. Refresh Token
- **URL:** `POST /api/v1/auth/refresh`
- **Auth:** None
```json
{
  "refresh_token": "your_refresh_token"
}
```

#### 4. Logout
- **URL:** `POST /api/v1/auth/logout`
- **Auth:** Required

---

### 👤 User Endpoints

#### 1. Get Profile
- **URL:** `GET /api/v1/user/profile`
- **Auth:** Required

#### 2. Update Profile
- **URL:** `PUT /api/v1/user/profile`
- **Auth:** Required
- **Schema:** `UserUpdate`
```json
{
  "full_name": "Jane Doe",
  "preferences": {
    "theme": "dark",
    "language": "en",
    "default_model": "llama-3.3-70b-versatile",
    "use_dual_models": true
  }
}
```

#### 3. Change Password
- **URL:** `POST /api/v1/user/change-password`
- **Auth:** Required
- **Schema:** `PasswordChange`
```json
{
  "current_password": "OldPassword123!",
  "new_password": "NewPassword456!"
}
```

#### 4. Change Email
- **URL:** `POST /api/v1/user/change-email`
- **Auth:** Required
- **Schema:** `EmailChange`
```json
{
  "new_email": "newemail@example.com",
  "password": "YourPassword123!"
}
```

---

### 💬 Conversation Endpoints

#### 1. Create Conversation
- **URL:** `POST /api/v1/conversations`
- **Auth:** Required
- **Schema:** `ConversationCreate`
```json
{
  "title": "My New Chat",
  "metadata": {
    "topic": "AI Discussion"
  }
}
```

#### 2. List Conversations
- **URL:** `GET /api/v1/conversations?page=1&page_size=20`
- **Auth:** Required

#### 3. Get Conversation
- **URL:** `GET /api/v1/conversations/{conversation_id}`
- **Auth:** Required

#### 4. Update Conversation
- **URL:** `PUT /api/v1/conversations/{conversation_id}`
- **Auth:** Required
```json
{
  "title": "Updated Title",
  "is_archived": false
}
```

#### 5. Delete Conversation
- **URL:** `DELETE /api/v1/conversations/{conversation_id}`
- **Auth:** Required

---

### 💬 Message Endpoints

#### 1. Create Message
- **URL:** `POST /api/v1/conversations/{conversation_id}/messages`
- **Auth:** Required
```json
{
  "role": "user",
  "content": "Hello, how can you help me?",
  "attachments": []
}
```

#### 2. Get Messages
- **URL:** `GET /api/v1/conversations/{conversation_id}/messages`
- **Auth:** Required

#### 3. Update Message
- **URL:** `PUT /api/v1/messages/{message_id}`
- **Auth:** Required
```json
{
  "content": "Updated message content"
}
```

#### 4. Delete Message
- **URL:** `DELETE /api/v1/messages/{message_id}`
- **Auth:** Required

---

### 🤖 Model Endpoints

#### 1. List Available Models
- **URL:** `GET /api/v1/models`
- **Auth:** None

**Response:**
```json
{
  "models": [
    {
      "name": "llama-3.3-70b-versatile",
      "display_name": "Llama 3.3 70B",
      "capabilities": ["text-generation", "chat"],
      "max_tokens": 8000,
      "avg_response_time": 2.5,
      "priority": "high",
      "available": true
    },
    {
      "name": "llama-3.1-8b-instant",
      "display_name": "Llama 3.1 8B Instant",
      "capabilities": ["text-generation", "chat"],
      "max_tokens": 8000,
      "avg_response_time": 0.8,
      "priority": "medium",
      "available": true
    }
  ]
}
```

#### 2. Get Model Recommendation
- **URL:** `POST /api/v1/models/recommend`
- **Auth:** None
- **Schema:** `ModelRecommendationRequest`
```json
{
  "prompt": "Explain quantum computing",
  "context": "educational",
  "max_tokens": 500
}
```

---

### 🧠 Inference Endpoints

#### 1. Generate Response (Guest Mode Supported)
- **URL:** `POST /api/v1/inference/generate`
- **Auth:** Optional
```json
{
  "messages": [
    {
      "role": "user",
      "content": "What is machine learning?"
    }
  ],
  "model": "llama-3.3-70b-versatile",
  "stream": true,
  "max_tokens": 500,
  "temperature": 0.7
}
```

---

### 🔍 Search Endpoints

#### 1. Web Search
- **URL:** `POST /api/v1/search`
- **Auth:** Required
- **Schema:** `SearchRequest`
```json
{
  "query": "latest AI developments 2025",
  "max_results": 10,
  "search_type": "web"
}
```

---

### 🔌 WebSocket Endpoints

#### 1. Chat WebSocket
- **URL:** `ws://localhost:8005/ws/chat`
- **Auth:** Required (token in query param: `?token=<jwt_token>`)

**Connect:**
```javascript
const ws = new WebSocket('ws://localhost:8005/ws/chat?token=YOUR_JWT_TOKEN');
```

**Send Message:**
```json
{
  "type": "chat",
  "conversation_id": "uuid",
  "content": "Your message here",
  "use_dual_models": true
}
```

**Receive Messages:**

1. **Model Selection Event:**
```json
{
  "type": "model_selection",
  "selected_model": "llama-3.3-70b-versatile",
  "score": 85,
  "reasons": ["well-balanced length", "well-structured", "powerful 70B model"],
  "all_models": ["llama-3.3-70b-versatile", "llama-3.1-8b-instant"],
  "message_id": "uuid"
}
```

2. **Token Streaming:**
```json
{
  "type": "token",
  "content": "Hello",
  "message_id": "uuid",
  "model_used": "llama-3.3-70b-versatile",
  "done": false
}
```

3. **Completion:**
```json
{
  "type": "token",
  "content": "",
  "message_id": "uuid",
  "model_used": "llama-3.3-70b-versatile",
  "done": true,
  "total_tokens": 150
}
```

4. **Error:**
```json
{
  "type": "error",
  "message": "Error description"
}
```

**Stop Generation:**
```json
{
  "type": "stop"
}
```

---

### 👨‍💼 Admin Endpoints

#### 1. List All Users
- **URL:** `GET /api/v1/admin/users?page=1&page_size=20`
- **Auth:** Required (Admin)

#### 2. Get User by ID
- **URL:** `GET /api/v1/admin/users/{user_id}`
- **Auth:** Required (Admin)

#### 3. Update User
- **URL:** `PUT /api/v1/admin/users/{user_id}`
- **Auth:** Required (Admin)
- **Schema:** `AdminUserUpdate`
```json
{
  "is_active": true,
  "full_name": "Updated Name"
}
```

#### 4. Delete User
- **URL:** `DELETE /api/v1/admin/users/{user_id}`
- **Auth:** Required (Admin)

---

### 💊 Health Endpoints

#### 1. Health Check
- **URL:** `GET /api/v1/health`
- **Auth:** None

**Response:**
```json
{
  "status": "healthy",
  "service": "api-gateway",
  "services": {
    "user": true,
    "conversation": true,
    "model_router": true,
    "inference": true,
    "websocket": true,
    "file": true,
    "search": true
  }
}
```

---

## 📊 Data Schemas

### User Schemas

#### UserCreate
```json
{
  "email": "string (email format, required)",
  "password": "string (min 8 chars, required)",
  "full_name": "string (optional)"
}
```

#### UserLogin
```json
{
  "email": "string (required)",
  "password": "string (required)"
}
```

#### UserUpdate
```json
{
  "full_name": "string (optional)",
  "preferences": {
    "theme": "light | dark | auto",
    "language": "string",
    "default_model": "string",
    "ui_density": "compact | comfortable | spacious",
    "use_dual_models": "boolean"
  }
}
```

### Conversation Schemas

#### ConversationCreate
```json
{
  "title": "string (default: 'New Conversation')",
  "metadata": "object (optional)"
}
```

#### Message
```json
{
  "id": "uuid",
  "conversation_id": "uuid",
  "role": "user | assistant | system",
  "content": "string",
  "model_used": "string (optional)",
  "attachments": "array",
  "metadata": "object",
  "created_at": "ISO timestamp"
}
```

### Model Schemas

#### Model
```json
{
  "name": "string",
  "display_name": "string",
  "capabilities": ["array of strings"],
  "max_tokens": "number",
  "avg_response_time": "number (seconds)",
  "priority": "high | medium | low",
  "available": "boolean",
  "description": "string (optional)"
}
```

#### ModelRecommendationRequest
```json
{
  "prompt": "string",
  "context": "string (optional)",
  "max_tokens": "number (optional)"
}
```

---

## 🚀 Quick Start Examples

### Using cURL

#### 1. Register and Login
```bash
# Register
curl -X POST http://localhost:8000/api/v1/auth/register \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "SecurePass123!",
    "full_name": "Test User"
  }'

# Login
curl -X POST http://localhost:8000/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{
    "email": "test@example.com",
    "password": "SecurePass123!"
  }'
```

#### 2. Create Conversation
```bash
curl -X POST http://localhost:8000/api/v1/conversations \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_TOKEN_HERE" \
  -d '{
    "title": "AI Discussion"
  }'
```

#### 3. List Models
```bash
curl http://localhost:8000/api/v1/models
```

### Using JavaScript/TypeScript

#### 1. Login
```typescript
const response = await fetch('http://localhost:8000/api/v1/auth/login', {
  method: 'POST',
  headers: {
    'Content-Type': 'application/json',
  },
  body: JSON.stringify({
    email: 'test@example.com',
    password: 'SecurePass123!'
  })
});

const { access_token } = await response.json();
```

#### 2. WebSocket Connection
```typescript
const token = 'YOUR_JWT_TOKEN';
const ws = new WebSocket(`ws://localhost:8005/ws/chat?token=${token}`);

ws.onopen = () => {
  ws.send(JSON.stringify({
    type: 'chat',
    conversation_id: 'your-conversation-id',
    content: 'Hello!',
    use_dual_models: true
  }));
};

ws.onmessage = (event) => {
  const message = JSON.parse(event.data);

  if (message.type === 'model_selection') {
    console.log('Selected:', message.selected_model);
    console.log('Reasons:', message.reasons);
  } else if (message.type === 'token') {
    if (message.done) {
      console.log('Response complete!');
    } else {
      console.log('Token:', message.content);
    }
  }
};
```

---

## 🔧 Environment Configuration

Required environment variables in `backend/.env`:

```bash
# API Configuration
API_V1_PREFIX=/api/v1
BACKEND_CORS_ORIGINS=["http://localhost:5173"]

# JWT
JWT_SECRET_KEY=your-secret-key
JWT_ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
REFRESH_TOKEN_EXPIRE_DAYS=7

# Database
DATABASE_URL=postgresql://user:password@localhost:5432/chatengine

# Cloud AI (Groq)
USE_CLOUD_AI=true
CLOUD_AI_PROVIDER=groq
GROQ_API_KEY=your-groq-api-key
GROQ_DEFAULT_MODEL=llama-3.3-70b-versatile

# Rate Limiting
RATE_LIMIT_PER_MINUTE=60
```

---

## 📦 Service Ports

| Service | Port | URL |
|---------|------|-----|
| API Gateway | 8000 | http://localhost:8000 |
| User Service | 8001 | http://localhost:8001 |
| Conversation Service | 8002 | http://localhost:8002 |
| Model Router | 8003 | http://localhost:8003 |
| Inference Service | 8004 | http://localhost:8004 |
| WebSocket Service | 8005 | http://localhost:8005 |
| File Service | 8006 | http://localhost:8006 |
| Search Service | 8007 | http://localhost:8007 |
| Frontend | 5173 | http://localhost:5173 |

---

## ⚡ Intelligent Model Selection

When `use_dual_models: true`, the system:

1. Queries both models in parallel:
   - `llama-3.3-70b-versatile` (powerful, comprehensive)
   - `llama-3.1-8b-instant` (fast, concise)

2. Evaluates responses using 5 criteria (100 points max):
   - **Length balance** (30 pts) - Optimal 50-500 words
   - **Structure quality** (25 pts) - Paragraphs, lists, formatting
   - **Code examples** (15 pts) - Technical depth indicators
   - **Specificity** (20 pts) - Numbers, examples, concrete terms
   - **Model capabilities** (10 pts) - Model-specific strengths

3. Selects and streams the best response

4. Sends metadata about the selection:
   - Selected model name
   - Selection score
   - Reasons for selection
   - All models compared

---

## 🛡️ Error Handling

All endpoints return standard HTTP status codes:

- **200** - Success
- **201** - Created
- **400** - Bad Request
- **401** - Unauthorized
- **403** - Forbidden
- **404** - Not Found
- **422** - Validation Error
- **429** - Rate Limit Exceeded
- **500** - Internal Server Error
- **503** - Service Unavailable

Error Response Format:
```json
{
  "detail": "Error message describing what went wrong"
}
```

---

## 📝 Notes

1. **Guest Mode**: The inference endpoint supports guest mode (no authentication) for testing
2. **Rate Limiting**: Currently set to 60 requests per minute per user
3. **Token Expiry**: Access tokens expire after 30 minutes, refresh tokens after 7 days
4. **WebSocket**: Requires valid JWT token in query parameter
5. **Dual Models**: Enabled by default in UI (`useDualModels: true`)

---

## 🔗 Quick Links

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- **Health Check:** http://localhost:8000/api/v1/health
- **Frontend:** http://localhost:5173

---

**Last Updated:** 2026-01-04
**Version:** 1.0.0
