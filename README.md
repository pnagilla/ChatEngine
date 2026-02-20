# ChatEngine - Multi-Model AI Chat Platform

> **Live Demo:** https://chat.nagilla.me

A full-stack AI chat application that queries **6 AI models in parallel**, each model **scores itself**, and the **best response wins**.

---

## 🎯 What Makes This Project Unique

```
User sends message
       ↓
┌──────────────────────────────────────┐
│     Query 6 AI Models in Parallel    │
│  ┌─────┐ ┌─────┐ ┌─────┐ ┌─────┐    │
│  │ M1  │ │ M2  │ │ M3  │ │ M4  │... │
│  │ 8/10│ │ 6/10│ │ 9/10│ │ 7/10│    │  ← Each model scores itself
│  └─────┘ └─────┘ └─────┘ └─────┘    │
└──────────────────────────────────────┘
       ↓
   Best score wins (M3: 9/10)
       ↓
   Stream response to user
```

**Result:** User always gets the best answer from 6 different AI perspectives.

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────┐
│                    FRONTEND                          │
│        React + TypeScript + TailwindCSS              │
│              Hosted on: Vercel                       │
│           URL: chat.nagilla.me                       │
└─────────────────────┬───────────────────────────────┘
                      │ REST API + WebSocket
                      ↓
┌─────────────────────────────────────────────────────┐
│               BACKEND (4 Microservices)              │
│                  Hosted on: Render                   │
│                                                      │
│  ┌──────────────┐  ┌──────────────┐                 │
│  │ API Gateway  │  │  WebSocket   │                 │
│  │   (Auth,     │  │  (Streaming, │                 │
│  │    CORS,     │  │   Multi-AI   │                 │
│  │  Rate Limit) │  │  Evaluation) │                 │
│  └──────────────┘  └──────────────┘                 │
│  ┌──────────────┐  ┌──────────────┐                 │
│  │    User      │  │ Conversation │                 │
│  │   Service    │  │   Service    │                 │
│  │  (JWT Auth)  │  │ (CRUD, Hist) │                 │
│  └──────────────┘  └──────────────┘                 │
└─────────────────────┬───────────────────────────────┘
                      │
         ┌────────────┴────────────┐
         ↓                         ↓
┌─────────────────┐      ┌─────────────────┐
│   PostgreSQL    │      │    Groq API     │
│     (Neon)      │      │   (6 Models)    │
│  users, convos, │      │ Llama, Mixtral  │
│    messages     │      │  Gemma, etc.    │
└─────────────────┘      └─────────────────┘
```

---

## 🔧 Tech Stack

| Layer | Technology | Why |
|-------|------------|-----|
| **Frontend** | React 18 + TypeScript | Type safety, component-based |
| **Styling** | TailwindCSS | Rapid UI development |
| **State** | Zustand | Lightweight (vs Redux) |
| **Real-time** | WebSocket | Token-by-token streaming |
| **Backend** | Python + FastAPI | Async, auto-docs, fast |
| **ORM** | SQLAlchemy 2.0 | Async database operations |
| **Database** | PostgreSQL (Neon) | Relational, reliable |
| **Cache** | Redis (Upstash) | Session, rate limiting |
| **AI** | Groq API | 6 models, 300+ tokens/sec |
| **Frontend Host** | Vercel | CDN, auto-deploy, HTTPS |
| **Backend Host** | Render | Auto-deploy, free tier |

---

## 🔐 Authentication Flow

```
┌─────────────────────────────────────────────────┐
│              JWT Token System                    │
│                                                  │
│  Access Token (15 min)  │  Refresh Token (7 days)│
│  - Used for API calls   │  - Gets new access token│
│  - Short-lived          │  - Long-lived          │
│  - In memory            │  - Secure storage      │
└─────────────────────────────────────────────────┘

Login Flow:
1. User enters email/password
2. Server validates credentials (bcrypt hash compare)
3. Server returns access_token + refresh_token
4. Frontend stores tokens
5. All API calls include: Authorization: Bearer <access_token>

Token Refresh (Automatic):
1. API returns 401 (token expired)
2. Frontend sends refresh_token to /auth/refresh
3. Server returns new access_token
4. Retry original request
5. User doesn't notice anything
```

---

## 💬 Real-Time Streaming (WebSocket)

```
Why WebSocket over HTTP?
─────────────────────────
HTTP:     Request → Wait → Full Response (slow UX)
WebSocket: Request → Token → Token → Token → Done (instant UX)

Flow:
┌──────────┐                           ┌──────────┐
│  Browser │                           │  Server  │
└────┬─────┘                           └────┬─────┘
     │                                      │
     │─────── WebSocket Connect ───────────>│
     │<────── Connection Accepted ──────────│
     │                                      │
     │─────── Send Message ────────────────>│
     │                                      ├── Query 6 AI models
     │                                      ├── Score each response
     │                                      ├── Select best (9/10)
     │<────── Token: "The" ─────────────────│
     │<────── Token: "answer" ──────────────│
     │<────── Token: "is" ──────────────────│
     │<────── Token: "..." ─────────────────│
     │<────── Complete + Score ─────────────│
     │                                      │
```

---

## 🗄️ Database Schema

```sql
users                    conversations              messages
┌──────────────────┐    ┌──────────────────┐      ┌──────────────────┐
│ id (UUID, PK)    │    │ id (UUID, PK)    │      │ id (UUID, PK)    │
│ email (unique)   │◄───│ user_id (FK)     │◄─────│ conversation_id  │
│ password_hash    │    │ title            │      │ role (user/asst) │
│ full_name        │    │ created_at       │      │ content          │
│ created_at       │    │ updated_at       │      │ model_used       │
└──────────────────┘    └──────────────────┘      │ score            │
                                                   │ created_at       │
Relationships:                                     └──────────────────┘
• 1 User → Many Conversations
• 1 Conversation → Many Messages
```

---

## 🤖 Multi-Model Evaluation

### The 6 Models:
| Model | Best For | Speed |
|-------|----------|-------|
| Llama 3.3 70B | General reasoning | Medium |
| Llama 4 Maverick 17B | Code generation | Fast |
| Llama 4 Scout 17B | Creative writing | Fast |
| Qwen3 32B | Multilingual | Medium |
| Kimi K2 | Analysis | Medium |
| Llama 3.1 8B | Quick answers | Very Fast |

### Self-Scoring Prompt:
```python
"""
Rate your response (1-10) on:
- Accuracy: Is information correct?
- Completeness: Fully answers question?
- Clarity: Easy to understand?
- Relevance: Addresses what was asked?

Respond: {"score": 8, "reason": "..."}
"""
```

### Parallel Execution (asyncio):
```python
# Query all 6 models simultaneously
results = await asyncio.gather(
    query_model("llama-3.3-70b", prompt),
    query_model("llama-4-maverick", prompt),
    query_model("qwen3-32b", prompt),
    # ... 3 more
)
# Total time = slowest model (NOT sum of all)
```

---

## 🌐 CORS Configuration

```
Problem: Frontend (chat.nagilla.me) ≠ Backend (onrender.com)
         Browser blocks cross-origin requests by default

Solution: Configure ALLOWED_ORIGINS in backend
┌─────────────────────────────────────────────────┐
│  ALLOWED_ORIGINS = [                            │
│    "https://chat.nagilla.me",      # Custom     │
│    "https://chat-engine...vercel", # Vercel     │
│    "http://localhost:5173"         # Dev        │
│  ]                                              │
└─────────────────────────────────────────────────┘

Preflight Flow:
Browser → OPTIONS /api/auth/login (Is this origin allowed?)
Server  → 200 OK + Access-Control-Allow-Origin: chat.nagilla.me
Browser → POST /api/auth/login (Actual request)
```

---

## 📊 Key Features

| Feature | Implementation |
|---------|---------------|
| **Guest Mode** | sessionStorage (no signup needed) |
| **User Mode** | PostgreSQL (persistent history) |
| **Streaming** | WebSocket (word-by-word) |
| **Multi-Model** | 6 AI models in parallel |
| **Self-Scoring** | Each model rates itself 1-10 |
| **JWT Auth** | Access (15min) + Refresh (7 days) |
| **Rate Limiting** | 60 requests/minute per user |
| **CORS** | Custom domain configured |

---

## 🚀 Deployment

| Component | Service | URL |
|-----------|---------|-----|
| Frontend | Vercel | chat.nagilla.me |
| API Gateway | Render | chatengine-api-gateway.onrender.com |
| WebSocket | Render | chatengine-websocket.onrender.com |
| User Service | Render | chatengine-user-service.onrender.com |
| Conversation | Render | chatengine-conversation-service.onrender.com |
| Database | Neon | PostgreSQL serverless |
| Cache | Upstash | Redis serverless |
| Domain | Namecheap | CNAME → Vercel |

---

## 🐛 Challenges Solved

### 1. Services Sleeping (Render Free Tier)
```
Problem:  Services sleep after 15 min → 30-60 sec cold start
Solution: UptimeRobot pings every 5 min → Services stay awake
```

### 2. CORS Not Working
```
Problem:  ALLOWED_ORIGINS env var showing as None
Debug:    Added logging → Found variable name mismatch
Solution: Delete + re-add variable in Render → Works
```

### 3. AI Thinking Tags Visible
```
Problem:  User sees: "<think>Let me analyze...</think> Answer..."
Solution: Regex to strip all <think>, <reasoning> tags before display
```

---

## 📈 Performance

| Metric | Value |
|--------|-------|
| Response time | 2-3 seconds |
| Streaming speed | ~150 tokens/sec |
| Database queries | <50ms (with indexes) |
| WebSocket latency | <10ms |
| Concurrent users | ~100 (free tier) |

---

## 🔮 Scaling Strategy

```
Current (Free Tier):          Scaled (Paid):
1 WebSocket instance    →     3 instances + Load Balancer
1 Database              →     1 Primary + 2 Read Replicas
No caching              →     Redis caching everywhere
100 users               →     10,000+ users
```

---

## 💡 Key Interview Points

1. **Full-Stack**: Built both frontend (React) and backend (Python)
2. **Microservices**: 4 independent services, can scale separately
3. **Real-Time**: WebSocket streaming like ChatGPT
4. **AI Integration**: 6 models, parallel queries, self-scoring
5. **Auth**: JWT with automatic token refresh
6. **Database**: PostgreSQL with proper indexing
7. **Production**: Deployed with custom domain, CORS, monitoring
8. **Problem-Solving**: Debugged CORS, cold starts, AI tags

---

## 🏃 Quick Start (Local)

```bash
# 1. Clone
git clone https://github.com/pnagilla/ChatEngine.git
cd ChatEngine

# 2. Backend
cd backend
pip install -r requirements.txt
uvicorn backend.services.api_gateway.main:app --reload --port 8000

# 3. Frontend
cd frontend
npm install
npm run dev

# 4. Open http://localhost:5173
```

---

## 📚 Documentation

- [INTERVIEW_PREP.md](INTERVIEW_PREP.md) - Interview Q&A
- [COMPLETE_PROJECT_EXPLANATION.md](COMPLETE_PROJECT_EXPLANATION.md) - Technical deep dive
- [BEGINNERS_GUIDE.md](BEGINNERS_GUIDE.md) - Simple explanations

---

## 📞 Links

- **Live:** https://chat.nagilla.me
- **GitHub:** https://github.com/pnagilla/ChatEngine
- **Portfolio:** https://nagilla.me

---

**Built by Prashanth Nagilla** | Full-Stack Developer
