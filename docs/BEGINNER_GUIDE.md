# ChatEngine: Complete Beginner's Guide 🚀

> A comprehensive end-to-end explanation of the ChatEngine project for beginners in web development and AI.

---

## Table of Contents

1. [What is ChatEngine?](#what-is-chatengine)
2. [The Big Picture](#the-big-picture)
3. [Architecture Breakdown](#architecture-breakdown)
4. [The Complete User Journey](#the-complete-user-journey)
5. [Authentication Flow](#authentication-flow)
6. [Docker & Docker Compose](#docker--docker-compose)
7. [Frontend Technologies Deep Dive](#frontend-technologies-deep-dive)
8. [Backend Technologies Deep Dive](#backend-technologies-deep-dive)
9. [The AI Pipeline](#the-ai-pipeline)
10. [Key Files Explained](#key-files-explained)
11. [Environment Variables](#environment-variables)
12. [Deployment Considerations](#deployment-considerations)
13. [Learning Path](#learning-path)
14. [Resources](#resources)

---

## What is ChatEngine?

ChatEngine is like **ChatGPT**, but built by you! It's a web application where users can chat with AI models. Think of it as your own AI chatbot that can answer questions, help with code, and have conversations.

### Key Features

- **Multi-Model AI**: Uses 6 different AI models simultaneously
- **Smart Selection**: Automatically picks the best response
- **Real-time Streaming**: See AI responses appear letter-by-letter
- **Guest & Authenticated Modes**: Try without login or save your chats
- **Modern UI**: Clean, responsive interface with dark mode

---

## The Big Picture

Imagine you're at a restaurant:
- **Frontend** = The dining area where customers sit (what users see)
- **Backend** = The kitchen where food is prepared (where the work happens)
- **Database** = The pantry storing ingredients (where data is saved)
- **AI Models** = The chefs cooking the food (AI that generates responses)

### System Architecture Diagram

```
┌─────────────────────────────────────────────────────────────┐
│                         FRONTEND                             │
│                    (React + TypeScript)                      │
│                    http://localhost:5173                     │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ HTTP/WebSocket
                     │
┌────────────────────▼────────────────────────────────────────┐
│                      API GATEWAY                             │
│                    (FastAPI - Port 8000)                     │
└─────┬──────┬──────┬──────┬──────┬──────┬──────┬────────────┘
      │      │      │      │      │      │      │
      │      │      │      │      │      │      │
┌─────▼──┐ ┌▼────┐ ┌▼────┐ ┌▼────┐ ┌▼────┐ ┌▼────┐ ┌▼──────┐
│ User   │ │Conv │ │Model│ │Infer│ │WS   │ │File │ │Search │
│Service │ │Svc  │ │Router│ │Svc │ │Svc  │ │Svc  │ │Svc    │
│:8001   │ │:8002│ │:8003│ │:8004│ │:8005│ │:8006│ │:8007  │
└────────┘ └─────┘ └─────┘ └─────┘ └─────┘ └─────┘ └───────┘
     │         │                        │
     │         │                        │
┌────▼─────────▼────────────────────────▼─────────────────────┐
│                      PostgreSQL Database                      │
│                         (Port 5432)                           │
└───────────────────────────────────────────────────────────────┘

┌───────────────────────────────────────────────────────────────┐
│                      Redis Cache                              │
│                         (Port 6379)                           │
└───────────────────────────────────────────────────────────────┘

┌───────────────────────────────────────────────────────────────┐
│                      Groq AI API (Cloud)                      │
│         6 Models: Llama 3.3, Llama 3.1, Qwen, etc.           │
└───────────────────────────────────────────────────────────────┘
```

---

## Architecture Breakdown

### 1. Frontend (What Users See)

**Technology Stack**: React + TypeScript + Vite

#### What are these?

**React**: A JavaScript library for building user interfaces. Think of it like building with LEGO blocks - each component is a reusable piece.

**TypeScript**: JavaScript with types - helps catch errors before they happen. Like spell-check for code!

**Vite**: A super-fast tool to build and run your React app. Much faster than older tools.

#### Project Structure

```
frontend/src/
├── components/              # UI building blocks
│   ├── organisms/          # Big components
│   │   ├── ChatInterface.tsx    # Main chat UI
│   │   ├── Sidebar.tsx          # Chat history sidebar
│   │   └── Navbar.tsx           # Top navigation
│   ├── molecules/          # Medium components
│   │   ├── MessageBubble.tsx    # Individual message
│   │   ├── MessageInput.tsx     # Text input field
│   │   └── ModelBadge.tsx       # AI model indicator
│   └── atoms/              # Small components
│       ├── Button.tsx           # Reusable button
│       ├── Input.tsx            # Reusable input
│       └── Icon.tsx             # Icons
├── stores/                 # State management (app memory)
│   └── chatStore.ts            # Chat data store
├── api/                    # Backend communication
│   ├── apiClient.ts            # HTTP requests
│   └── websocketClient.ts      # WebSocket connection
├── types/                  # TypeScript definitions
│   └── index.ts                # Type definitions
├── utils/                  # Helper functions
│   └── GuestStorageManager.ts  # Guest mode storage
└── App.tsx                 # Root component
```

#### What Happens When You Type a Message?

1. **User Input**: You type "Hello" in the `<MessageInput>` component
2. **Event Capture**: React captures your text in component state
3. **Validation**: Checks if message is not empty
4. **Display**: Your message appears in the chat using `<MessageBubble>`
5. **Send**: Message sent to backend via WebSocket
6. **Loading State**: Shows "Evaluating 0/6 models" indicator
7. **Streaming**: AI response streams back letter-by-letter
8. **Rendering**: Markdown formatted (bold, code blocks, lists)

#### Key Frontend Concepts

**Components**: Reusable UI pieces
```typescript
function MessageBubble({ message }: MessageBubbleProps) {
  return (
    <div className="message-bubble">
      {message.content}
    </div>
  );
}
```

**State**: Data that can change
```typescript
const [messages, setMessages] = useState([]);
```

**Props**: Data passed to components
```typescript
<MessageBubble message={msg} isStreaming={true} />
```

---

### 2. Backend (The Brain)

**Technology Stack**: Python + FastAPI

#### What are these?

**Python**: A programming language that's easy to read and write. Great for AI/ML work.

**FastAPI**: A modern framework to build APIs (Application Programming Interfaces) - basically, ways for frontend and backend to talk.

#### Microservices Architecture

Think of it like different departments in a company - each service has a specific job.

#### a) API Gateway (Port 8000) - The Receptionist

**Purpose**: First point of contact for all requests

**Responsibilities**:
- Routes requests to the right service
- Handles authentication
- Acts as a traffic cop

**Example**:
```python
# api_gateway/main.py
@app.get("/api/v1/conversations")
async def get_conversations():
    # Forward to conversation service
    response = await conversation_service.get_conversations()
    return response
```

#### b) User Service (Port 8001) - The HR Department

**Purpose**: Manages user accounts

**Responsibilities**:
- User signup
- User login
- Password management
- JWT token generation

**How Login Works**:
```
1. User enters email/password in frontend
2. Frontend: POST /api/v1/auth/login
3. User Service checks database for user
4. If password correct: Generate JWT token
5. Return token to frontend
6. Frontend stores token in localStorage
7. Token used for all future requests
```

**Code Example**:
```python
# user_service/main.py
@app.post("/auth/login")
async def login(email: str, password: str):
    user = await db.get_user_by_email(email)

    if not user or not verify_password(password, user.password_hash):
        raise HTTPException(status_code=401, detail="Invalid credentials")

    # Create JWT token
    token = create_jwt_token(user.id)

    return {"access_token": token, "user": user}
```

**Database Table**:
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY,
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW()
);
```

#### c) Conversation Service (Port 8002) - The Filing Cabinet

**Purpose**: Stores and retrieves chat conversations

**Responsibilities**:
- Create new conversations
- List user conversations
- Retrieve chat history
- Save messages

**Database Tables**:
```sql
CREATE TABLE conversations (
    id UUID PRIMARY KEY,
    user_id UUID REFERENCES users(id),
    title VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

CREATE TABLE messages (
    id UUID PRIMARY KEY,
    conversation_id UUID REFERENCES conversations(id),
    role VARCHAR(20), -- 'USER' or 'ASSISTANT'
    content TEXT,
    model_used VARCHAR(100),
    context_data JSONB, -- Stores scores, alternatives
    created_at TIMESTAMP DEFAULT NOW()
);
```

**Code Example**:
```python
# conversation_service/main.py
@app.post("/conversations")
async def create_conversation(title: str, user_id: UUID):
    conversation = Conversation(
        id=uuid4(),
        user_id=user_id,
        title=title
    )
    db.add(conversation)
    await db.commit()
    return conversation

@app.get("/conversations/{conversation_id}/messages")
async def get_messages(conversation_id: UUID):
    messages = await db.execute(
        select(Message)
        .where(Message.conversation_id == conversation_id)
        .order_by(Message.created_at)
    )
    return messages.scalars().all()
```

#### d) Model Router (Port 8003) - The Decision Maker

**Purpose**: Analyzes questions and selects the best AI model

**Note**: Currently bypassed in favor of multi-model evaluation

**Original Logic**:
```python
def select_model(prompt: str) -> str:
    """Select best model based on prompt characteristics"""

    if "code" in prompt.lower() or "python" in prompt.lower():
        return "code-llama-34b"  # Best for coding

    elif len(prompt) > 500:
        return "llama-3.3-70b"   # Best for complex reasoning

    else:
        return "llama-3.1-8b"    # Fast for simple queries
```

#### e) Inference Service (Port 8004) - The AI Handler

**Purpose**: Communicates with AI models

**Responsibilities**:
- Send prompts to Groq API
- Handle streaming responses
- Manage API keys
- Error handling

**Code Example**:
```python
# inference_service/main.py
async def generate_streaming_response(
    messages: list,
    model: str,
    provider: str = "groq"
):
    """Stream AI response from Groq API"""

    client = AsyncGroq(api_key=os.getenv("GROQ_API_KEY"))

    stream = await client.chat.completions.create(
        model=model,
        messages=messages,
        stream=True,  # Enable streaming
        temperature=0.7,
        max_tokens=2048
    )

    async for chunk in stream:
        if chunk.choices[0].delta.content:
            yield {
                "message": {
                    "content": chunk.choices[0].delta.content
                }
            }
```

#### f) WebSocket Service (Port 8005) - The Live Connection

**Purpose**: Real-time bidirectional communication

**Why WebSocket?**
- Traditional HTTP: Client asks, server responds (like sending letters)
- WebSocket: Both can send anytime (like a phone call)

**Benefits**:
- Real-time updates
- Low latency
- Efficient for streaming

**WebSocket Flow**:
```
1. Page loads → WebSocket connects (handshake)
2. User sends message → Goes through WebSocket
3. Backend processes → Streams response chunks
4. Frontend receives chunks → Displays letter-by-letter
5. Connection stays open for next message
```

**Code Example**:
```python
# websocket_service/main.py
@app.websocket("/ws/chat")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    connection_id = str(uuid4())

    try:
        while True:
            # Receive message from client
            data = await websocket.receive_json()

            if data["type"] == "chat":
                # Stream AI response
                async for chunk in generate_response(data["message"]):
                    await websocket.send_json({
                        "type": "token",
                        "content": chunk
                    })

                # Send completion
                await websocket.send_json({
                    "type": "done"
                })

    except WebSocketDisconnect:
        print(f"Client {connection_id} disconnected")
```

**Frontend WebSocket Client**:
```typescript
class WebSocketClient {
  private ws: WebSocket | null = null;

  connect() {
    this.ws = new WebSocket('ws://localhost:8005/ws/chat');

    this.ws.onopen = () => {
      console.log('Connected to WebSocket');
    };

    this.ws.onmessage = (event) => {
      const data = JSON.parse(event.data);

      if (data.type === 'token') {
        // Append token to current message
        this.appendToken(data.content);
      } else if (data.type === 'done') {
        // Response complete
        this.markComplete();
      }
    };
  }

  sendMessage(message: string) {
    this.ws?.send(JSON.stringify({
      type: 'chat',
      message: message
    }));
  }
}
```

#### g) File Service (Port 8006) - The File Handler

**Purpose**: Handle file uploads and processing

**Responsibilities**:
- Accept file uploads (images, PDFs, documents)
- Validate file types and sizes
- Store files securely
- Extract text from documents
- Process images for AI

**Code Example**:
```python
# file_service/main.py
@app.post("/upload")
async def upload_file(file: UploadFile):
    # Validate file
    if file.size > 10 * 1024 * 1024:  # 10MB limit
        raise HTTPException(400, "File too large")

    # Save file
    file_path = f"uploads/{uuid4()}_{file.filename}"
    with open(file_path, "wb") as f:
        f.write(await file.read())

    return {"file_id": file_path}
```

#### h) Search Service (Port 8007) - The Google Integration

**Purpose**: Web search functionality

**Responsibilities**:
- Search the web
- Fetch search results
- Parse and format results

---

### 3. Database (PostgreSQL) - The Memory

**What is PostgreSQL?**
PostgreSQL is like an Excel spreadsheet on steroids - it stores data in tables with rows and columns, but can handle millions of records with complex relationships.

#### Main Tables

**users table**:
```sql
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    email VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    name VARCHAR(255),
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

**conversations table**:
```sql
CREATE TABLE conversations (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    user_id UUID REFERENCES users(id) ON DELETE CASCADE,
    title VARCHAR(255) DEFAULT 'New Chat',
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);
```

**messages table**:
```sql
CREATE TABLE messages (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    conversation_id UUID REFERENCES conversations(id) ON DELETE CASCADE,
    role VARCHAR(20) CHECK (role IN ('USER', 'ASSISTANT')),
    content TEXT NOT NULL,
    model_used VARCHAR(100),
    context_data JSONB,  -- Stores scores, alternatives, etc.
    created_at TIMESTAMP DEFAULT NOW()
);
```

#### Example Data Flow

**Creating a conversation**:
```sql
-- User creates new chat
INSERT INTO conversations (user_id, title)
VALUES ('user-uuid-here', 'Python Help')
RETURNING id, title, created_at;
```

**Saving a message**:
```sql
-- User sends message
INSERT INTO messages (conversation_id, role, content)
VALUES ('conv-uuid-here', 'USER', 'What is Python?');

-- AI responds
INSERT INTO messages (conversation_id, role, content, model_used, context_data)
VALUES (
    'conv-uuid-here',
    'ASSISTANT',
    'Python is a programming language...',
    'llama-3.3-70b-versatile',
    '{"score": 9, "reason": "Comprehensive answer", "alternatives": [...]}'
);
```

**Retrieving conversation history**:
```sql
-- Get all messages for a conversation
SELECT role, content, model_used, created_at
FROM messages
WHERE conversation_id = 'conv-uuid-here'
ORDER BY created_at ASC;
```

#### Database Relationships

```
users (1) ────── (many) conversations
                           │
                           │
                           │ (1)
                           │
                           │
                           └───── (many) messages
```

- **One user** can have **many conversations**
- **One conversation** can have **many messages**
- If a user is deleted, all their conversations are deleted (CASCADE)
- If a conversation is deleted, all its messages are deleted (CASCADE)

#### SQLAlchemy ORM

Instead of writing raw SQL, we use SQLAlchemy to work with database using Python objects.

**Model Definition**:
```python
from sqlalchemy import Column, String, DateTime, ForeignKey
from sqlalchemy.dialects.postgresql import UUID

class Message(Base):
    __tablename__ = "messages"

    id = Column(UUID, primary_key=True, default=uuid4)
    conversation_id = Column(UUID, ForeignKey("conversations.id"))
    role = Column(Enum(MessageRole))
    content = Column(String)
    model_used = Column(String)
    context_data = Column(JSONB)
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    conversation = relationship("Conversation", back_populates="messages")
```

**Using the Model**:
```python
# Create
new_message = Message(
    conversation_id=conv_id,
    role=MessageRole.USER,
    content="Hello!"
)
db.add(new_message)
await db.commit()

# Query
messages = await db.execute(
    select(Message)
    .where(Message.conversation_id == conv_id)
    .order_by(Message.created_at)
)
result = messages.scalars().all()
```

---

### 4. Redis - The Quick Access Memory

**What is Redis?**
Redis is like sticky notes on your desk - super fast to read/write, but data is temporary (in-memory).

**Use Cases**:

1. **Caching**: Store frequently accessed data
```python
# Cache user data for 1 hour
redis.set(f"user:{user_id}", user_data, ex=3600)

# Get from cache (much faster than database)
cached_user = redis.get(f"user:{user_id}")
```

2. **Session Management**: Remember logged-in users
```python
# Store session
redis.set(f"session:{session_id}", user_id, ex=86400)  # 24 hours

# Check session
user_id = redis.get(f"session:{session_id}")
```

3. **Rate Limiting**: Prevent spam
```python
# Allow 10 requests per minute
key = f"rate_limit:{user_id}:{current_minute}"
count = redis.incr(key)
redis.expire(key, 60)

if count > 10:
    raise HTTPException(429, "Too many requests")
```

**Speed Comparison**:
```
Without Redis (Database Query):
User data fetch: ~50ms

With Redis (Cache):
User data fetch: ~2ms (25x faster!)
```

---

### 5. AI Models (The Smart Part)

We use **Groq API** - a cloud service that hosts AI models.

#### Available Models

1. **Llama 3.3 70B Versatile** (`llama-3.3-70b-versatile`)
   - Parameters: 70 billion
   - Best for: Complex reasoning, detailed explanations
   - Speed: Medium
   - Quality: Excellent

2. **Llama 3.1 8B Instant** (`llama-3.1-8b-instant`)
   - Parameters: 8 billion
   - Best for: Quick responses, simple questions
   - Speed: Very fast
   - Quality: Good

3. **Meta Llama 4 Maverick 17B** (`meta-llama/llama-4-maverick-17b-128e-instruct`)
   - Parameters: 17 billion
   - Best for: Balanced performance
   - Speed: Fast
   - Quality: Very good

4. **Meta Llama 4 Scout 17B** (`meta-llama/llama-4-scout-17b-16e-instruct`)
   - Parameters: 17 billion
   - Best for: Quick exploration tasks
   - Speed: Fast
   - Quality: Very good

5. **Qwen 3 32B** (`qwen/qwen3-32b`)
   - Parameters: 32 billion
   - Best for: Multilingual tasks, code generation
   - Speed: Medium
   - Quality: Excellent

6. **Moonshot Kimi K2** (`moonshotai/kimi-k2-instruct`)
   - Parameters: Unknown
   - Best for: Creative writing, conversational tasks
   - Speed: Medium
   - Quality: Excellent

#### How AI Models Work (Simplified)

1. **Training**: Model learns from billions of text examples
2. **Input**: You give it a prompt: "Explain photosynthesis"
3. **Processing**: Model predicts next word, then next, then next...
4. **Output**: "Photosynthesis is the process by which plants..."

#### Groq API Integration

**Setup**:
```python
from groq import AsyncGroq

client = AsyncGroq(api_key=os.getenv("GROQ_API_KEY"))
```

**Making a Request**:
```python
async def generate_response(prompt: str, model: str):
    response = await client.chat.completions.create(
        model=model,
        messages=[
            {"role": "user", "content": prompt}
        ],
        temperature=0.7,  # Creativity (0-2, higher = more creative)
        max_tokens=2048,  # Max response length
        stream=True       # Stream response
    )

    async for chunk in response:
        content = chunk.choices[0].delta.content
        if content:
            yield content
```

**Parameters Explained**:
- **temperature**: Controls randomness
  - 0.0 = Deterministic, same answer every time
  - 1.0 = Balanced creativity
  - 2.0 = Very creative, more random

- **max_tokens**: Maximum response length
  - 1 token ≈ 0.75 words
  - 2048 tokens ≈ 1500 words

- **stream**: Return response incrementally
  - True = Letter-by-letter (better UX)
  - False = Wait for complete response

---

## The Complete User Journey

Let me walk you through what happens when you chat, step-by-step.

### Step 1: Opening the App

```
┌─────────────────────────────────────────────────────────┐
│ 1. User opens browser → http://localhost:5173          │
└───────────────────┬─────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────┐
│ 2. Frontend (React) loads                               │
│    - App.tsx renders                                    │
│    - Router sets up routes                              │
│    - ChatPage component mounts                          │
└───────────────────┬─────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────┐
│ 3. Check authentication                                 │
│    - Look for token in localStorage                     │
│    - If found: User is logged in                        │
│    - If not: Show login or "Continue as Guest"          │
└───────────────────┬─────────────────────────────────────┘
                    │
          ┌─────────┴─────────┐
          │                   │
          ▼                   ▼
┌──────────────────┐  ┌─────────────────┐
│ Authenticated    │  │ Guest Mode      │
│ - Load from DB   │  │ - Load from     │
│ - Past chats     │  │   sessionStorage│
└────────┬─────────┘  └────────┬────────┘
         │                     │
         └──────────┬──────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────┐
│ 4. Connect WebSocket                                    │
│    ws://localhost:8005/ws/chat                          │
│    - Handshake                                          │
│    - Connection established                             │
└───────────────────┬─────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────┐
│ 5. UI ready                                             │
│    - Show chat interface                                │
│    - Input field active                                 │
│    - Sidebar with conversations (if authenticated)      │
└─────────────────────────────────────────────────────────┘
```

### Step 2: Sending a Message

**User Action**: Types "Explain machine learning in simple terms" and clicks Send

```
┌─────────────────────────────────────────────────────────┐
│ FRONTEND                                                │
└─────────────────────────────────────────────────────────┘

1. MessageInput component captures text
   - Input onChange updates state
   - User clicks Send button

2. Validation
   - Check: Not empty? ✓
   - Check: Not too long? ✓

3. Optimistic UI update
   - Add user message to chat immediately
   - Don't wait for backend confirmation

4. Send via WebSocket
   ```typescript
   wsClient.send({
     type: "chat",
     message: "Explain machine learning in simple terms",
     conversation_id: "abc-123",
     evaluate_all_models: true
   });
   ```

5. Show loading state
   - Display: "Evaluating 0/6 models"
   - Show animated dots

┌─────────────────────────────────────────────────────────┐
│ BACKEND - WebSocket Service                            │
└─────────────────────────────────────────────────────────┘

6. WebSocket receives message
   - Parse JSON
   - Extract: message, conversation_id
   - Log: "chat_message_received"

7. Check user type
   - Query database for conversation
   - If found: Authenticated user
   - If not found: Guest user

8a. Authenticated user flow:
   - Save user message to database
   - Load conversation history (last 20 messages)
   - Format for AI: [{role: "user", content: "..."}]

8b. Guest user flow:
   - Skip database (no saving)
   - Use in-memory messages only
   - Format for AI: [{role: "user", content: "..."}]

9. Call stream_all_models_with_selection()
   - Pass: prompt, history, connection_id, is_guest flag
```

### Step 3: Multi-Model Evaluation (The Magic!)

```
┌─────────────────────────────────────────────────────────┐
│ stream_all_models_with_selection()                     │
└─────────────────────────────────────────────────────────┘

1. Prepare models list
   all_models = [
     "llama-3.3-70b-versatile",
     "llama-3.1-8b-instant",
     "meta-llama/llama-4-maverick-17b-128e-instruct",
     "meta-llama/llama-4-scout-17b-16e-instruct",
     "qwen/qwen3-32b",
     "moonshotai/kimi-k2-instruct"
   ]

2. Send initial progress to frontend
   {
     type: "evaluation_progress",
     total_models: 6,
     completed_models: 0,
     status: "querying"
   }

3. Query ALL 6 models in parallel (asyncio.gather)

   For each model concurrently:

   ┌──────────────────────────────────────┐
   │ Model 1: Llama 3.3 70B               │
   ├──────────────────────────────────────┤
   │ a) Send prompt to Groq API           │
   │ b) Stream response chunks            │
   │ c) Collect full response             │
   │ d) Ask model to self-score (1-10)    │
   │ e) Store: {content, score, reason}   │
   │ f) Update progress → 1/6 complete    │
   └──────────────────────────────────────┘

   ┌──────────────────────────────────────┐
   │ Model 2: Llama 3.1 8B                │
   ├──────────────────────────────────────┤
   │ (same process as Model 1)            │
   │ Update progress → 2/6 complete       │
   └──────────────────────────────────────┘

   ... (Models 3, 4, 5, 6 running simultaneously)

4. Progress updates sent to frontend
   {
     type: "evaluation_progress",
     completed_models: 1,
     total_models: 6
   }

   Frontend displays: "Evaluating 1/6 models"

5. All models complete
   responses = {
     "llama-3.3-70b": {
       content: "Machine learning is...",
       score: 9,
       reason: "Comprehensive and clear explanation"
     },
     "llama-3.1-8b": {
       content: "ML is a way...",
       score: 7,
       reason: "Good but lacks depth"
     },
     ...
   }

6. Select winner
   - Sort by score
   - Pick highest: llama-3.3-70b (score: 9)

7. Prepare alternatives list
   alternatives = [
     {model: "llama-3.1-8b", score: 7, content: "...", reason: "..."},
     {model: "qwen/qwen3-32b", score: 8, content: "...", reason: "..."},
     ...
   ]

8. Send selection info to frontend
   {
     type: "model_selection",
     selected_model: "Llama 3.3 70B Versatile",
     score: 9,
     reason: "Comprehensive and clear explanation",
     alternatives: [...],
     message_id: "msg-uuid"
   }
```

### Step 4: Streaming the Response

```
┌─────────────────────────────────────────────────────────┐
│ BACKEND - Stream Winner's Response                     │
└─────────────────────────────────────────────────────────┘

1. Get winner's full response
   content = responses["llama-3.3-70b"]["content"]

2. Stream character by character
   for i, char in enumerate(content):
     await websocket.send_json({
       "type": "token",
       "content": char
     })
     await asyncio.sleep(0.01)  # Small delay for effect

3. Send completion
   await websocket.send_json({
     "type": "done"
   })

4. Save to database (if authenticated)
   if not is_guest:
     new_message = Message(
       conversation_id=conv_id,
       role=MessageRole.ASSISTANT,
       content=content,
       model_used="llama-3.3-70b-versatile",
       context_data={
         "self_score": 9,
         "score_reason": "Comprehensive and clear",
         "alternatives": alternatives
       }
     )
     db.add(new_message)
     await db.commit()

5. Guest mode alternative
   if is_guest:
     # Skip database
     # Frontend saves to sessionStorage

┌─────────────────────────────────────────────────────────┐
│ FRONTEND - Display Response                            │
└─────────────────────────────────────────────────────────┘

6. Receive model_selection message
   - Store in state: modelSelectionInfo
   - Hide progress indicator
   - Show model badge with score

7. Receive token messages
   - Append each character to current message
   - Re-render MessageBubble
   - User sees: "M" → "Ma" → "Mac" → "Mach" → ...

8. Markdown rendering
   - ReactMarkdown component processes content
   - **bold** → <strong>bold</strong>
   - `code` → <code>code</code>
   - ```python``` → Syntax highlighted code block

9. Receive done message
   - Mark message as complete
   - Stop showing cursor/loading state
   - Enable "See other responses" button

10. Save to store
    - Zustand: addMessage(newMessage)
    - Guest: GuestStorageManager.saveMessage()
```

### Step 5: Viewing Alternatives

```
User clicks "See other responses (5)"

1. Toggle state
   setShowAlternatives(true)

2. Render alternatives
   {modelSelectionInfo.alternatives.map(alt => (
     <div key={alt.model}>
       <div>{alt.model_name}</div>
       <div>Score: {alt.score}/10</div>
       <div>{alt.reason}</div>
       <ReactMarkdown>{alt.content}</ReactMarkdown>
     </div>
   ))}

3. Display all 5 alternative responses
   - Llama 3.1 8B: Score 7/10
   - Qwen 3 32B: Score 8/10
   - Llama 4 Maverick: Score 8/10
   - Llama 4 Scout: Score 7/10
   - Moonshot Kimi: Score 8/10
```

---

## Authentication Flow

### Authenticated User Journey

```
┌─────────────────────────────────────────────────────────┐
│ 1. User visits login page                              │
└───────────────────┬─────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────┐
│ 2. Enter credentials                                    │
│    Email: user@example.com                              │
│    Password: mypassword123                              │
└───────────────────┬─────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────┐
│ 3. Frontend: POST /api/v1/auth/login                    │
│    Body: {email, password}                              │
└───────────────────┬─────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────┐
│ 4. User Service receives request                       │
│    - Query database for user                            │
│    - Check if email exists                              │
│    - Verify password hash                               │
└───────────────────┬─────────────────────────────────────┘
                    │
          ┌─────────┴─────────┐
          │                   │
    Incorrect              Correct
          │                   │
          ▼                   ▼
   ┌─────────────┐     ┌────────────────────┐
   │ Return 401  │     │ Generate JWT token │
   │ Error       │     │ Payload: user_id   │
   └─────────────┘     │ Sign with secret   │
                       └─────────┬──────────┘
                                 │
                                 ▼
                       ┌────────────────────┐
                       │ Return 200 OK      │
                       │ {                  │
                       │   access_token,    │
                       │   user: {...}      │
                       │ }                  │
                       └─────────┬──────────┘
                                 │
                                 ▼
┌─────────────────────────────────────────────────────────┐
│ 5. Frontend receives token                              │
│    - Store in localStorage                              │
│    - Set in API client headers                          │
│    - Redirect to chat page                              │
└───────────────────┬─────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────┐
│ 6. All subsequent requests include token                │
│    Headers: {                                           │
│      Authorization: "Bearer <token>"                    │
│    }                                                    │
└─────────────────────────────────────────────────────────┘
```

**JWT Token Structure**:
```
Header.Payload.Signature

Header: {
  "alg": "HS256",
  "typ": "JWT"
}

Payload: {
  "user_id": "abc-123",
  "exp": 1735689600  // Expiration timestamp
}

Signature: HMACSHA256(
  base64(header) + "." + base64(payload),
  secret_key
)
```

### Guest User Journey

```
┌─────────────────────────────────────────────────────────┐
│ 1. User clicks "Continue as Guest"                      │
└───────────────────┬─────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────┐
│ 2. Frontend sets guest mode                             │
│    - No API calls                                       │
│    - Generate conversation ID in browser                │
│    - conversation_id = uuid4()                          │
└───────────────────┬─────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────┐
│ 3. Create empty conversation                            │
│    conversation = {                                     │
│      id: "guest-abc-123",                               │
│      title: "New Chat",                                 │
│      messages: []                                       │
│    }                                                    │
└───────────────────┬─────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────┐
│ 4. Save to sessionStorage                               │
│    sessionStorage.setItem(                              │
│      'guest_conversations',                             │
│      JSON.stringify([conversation])                     │
│    )                                                    │
└───────────────────┬─────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────┐
│ 5. Connect WebSocket (just like authenticated)         │
│    - WebSocket doesn't require auth                     │
│    - Can send/receive messages                          │
└───────────────────┬─────────────────────────────────────┘
                    │
                    ▼
┌─────────────────────────────────────────────────────────┐
│ 6. When user sends message                              │
│    - Send via WebSocket                                 │
│    - Backend: is_guest = True (conversation not in DB)  │
│    - Backend: Skip database saves                       │
│    - Frontend: Save messages to sessionStorage          │
└─────────────────────────────────────────────────────────┘
```

**sessionStorage vs localStorage**:
- **sessionStorage**: Cleared when browser tab closes
- **localStorage**: Persists until manually cleared

**Guest Storage Structure**:
```typescript
// sessionStorage key: "guest_conversations"
{
  conversations: [
    {
      id: "guest-abc-123",
      title: "My Chat",
      created_at: "2024-01-01T12:00:00Z",
      messages: [
        {
          id: "msg-1",
          role: "user",
          content: "Hello",
          created_at: "2024-01-01T12:00:00Z"
        },
        {
          id: "msg-2",
          role: "assistant",
          content: "Hi! How can I help?",
          model_used: "llama-3.3-70b",
          created_at: "2024-01-01T12:00:01Z"
        }
      ]
    }
  ],
  current_conversation_id: "guest-abc-123"
}
```

---

## Docker & Docker Compose

### What is Docker?

**Simple Explanation**: Docker is like shipping containers for software. Just as shipping containers can hold any cargo and fit on any ship, Docker containers can hold any app and run on any computer.

**Benefits**:
- **Consistency**: Works the same on your laptop, server, anywhere
- **Isolation**: Each service runs independently
- **Easy setup**: One command starts everything
- **No conflicts**: Python 3.11 in one container, Python 3.9 in another

### Docker Concepts

**Image**: Blueprint for a container (like a recipe)
**Container**: Running instance of an image (like the cooked dish)
**Dockerfile**: Instructions to build an image

**Example Dockerfile**:
```dockerfile
# Start from Python 3.11
FROM python:3.11-slim

# Set working directory
WORKDIR /app

# Copy and install dependencies
COPY requirements.txt .
RUN pip install -r requirements.txt

# Copy application code
COPY . .

# Run the application
CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

### Docker Compose

**What is it?**: Tool to run multiple Docker containers together

**docker-compose.yml** (simplified):
```yaml
version: '3.8'

services:
  # Frontend container
  frontend:
    build: ./frontend
    ports:
      - "5173:5173"  # Map port 5173 on host to port 5173 in container
    volumes:
      - ./frontend:/app  # Sync code changes
    environment:
      - VITE_API_URL=http://localhost:8000

  # API Gateway container
  api-gateway:
    build: ./backend
    command: uvicorn backend.services.api_gateway.main:app --host 0.0.0.0 --port 8000
    ports:
      - "8000:8000"
    depends_on:
      - postgres
      - redis
    environment:
      - DATABASE_URL=postgresql+asyncpg://chatengine:chatengine@postgres:5432/chatengine
      - REDIS_URL=redis://redis:6379/0

  # WebSocket Service container
  websocket-service:
    build: ./backend
    command: uvicorn backend.services.websocket_service.main:app --host 0.0.0.0 --port 8005
    ports:
      - "8005:8005"
    depends_on:
      - postgres
      - redis
    environment:
      - DATABASE_URL=postgresql+asyncpg://chatengine:chatengine@postgres:5432/chatengine
      - GROQ_API_KEY=${GROQ_API_KEY}

  # PostgreSQL container
  postgres:
    image: postgres:15-alpine
    ports:
      - "5432:5432"
    environment:
      - POSTGRES_USER=chatengine
      - POSTGRES_PASSWORD=chatengine
      - POSTGRES_DB=chatengine
    volumes:
      - postgres_data:/var/lib/postgresql/data  # Persist data

  # Redis container
  redis:
    image: redis:7-alpine
    ports:
      - "6379:6379"

volumes:
  postgres_data:  # Named volume for database persistence
```

### Docker Commands

**Start all services**:
```bash
docker-compose up -d
# -d = detached mode (runs in background)
```

**Stop all services**:
```bash
docker-compose down
```

**View logs**:
```bash
docker-compose logs -f websocket-service
# -f = follow (live tail)
```

**Restart a service**:
```bash
docker-compose restart websocket-service
```

**Rebuild a service**:
```bash
docker-compose build websocket-service
docker-compose up -d websocket-service
```

**Execute command in container**:
```bash
docker-compose exec api-gateway alembic upgrade head
```

**View running containers**:
```bash
docker-compose ps
```

---

## Frontend Technologies Deep Dive

### 1. React Hooks

**Hooks**: Special functions that let you use React features

**useState** - Remember values:
```typescript
const [count, setCount] = useState(0);

// Read: count
// Update: setCount(count + 1)
```

**useEffect** - Run code on mount/update:
```typescript
useEffect(() => {
  // Runs after component renders
  console.log('Component mounted');

  // Cleanup function (optional)
  return () => {
    console.log('Component unmounting');
  };
}, []); // Empty array = run once on mount
```

**useEffect with dependencies**:
```typescript
useEffect(() => {
  // Runs whenever conversationId changes
  loadMessages(conversationId);
}, [conversationId]);
```

### 2. Zustand State Management

**What is Zustand?**: Global state management (like React Context but simpler)

**Creating a Store**:
```typescript
// stores/chatStore.ts
import create from 'zustand';

interface ChatState {
  messages: Message[];
  conversations: Conversation[];
  currentConversation: Conversation | null;

  // Actions
  addMessage: (message: Message) => void;
  setConversations: (conversations: Conversation[]) => void;
  setCurrentConversation: (conversation: Conversation | null) => void;
}

export const useChatStore = create<ChatState>((set) => ({
  // Initial state
  messages: [],
  conversations: [],
  currentConversation: null,

  // Actions
  addMessage: (message) =>
    set((state) => ({
      messages: [...state.messages, message]
    })),

  setConversations: (conversations) =>
    set({ conversations }),

  setCurrentConversation: (conversation) =>
    set({ currentConversation: conversation })
}));
```

**Using the Store**:
```typescript
function ChatInterface() {
  // Subscribe to specific state
  const messages = useChatStore((state) => state.messages);
  const addMessage = useChatStore((state) => state.addMessage);

  const handleSend = (text: string) => {
    addMessage({
      id: uuid(),
      role: 'user',
      content: text,
      created_at: new Date().toISOString()
    });
  };

  return (
    <div>
      {messages.map(msg => <MessageBubble key={msg.id} message={msg} />)}
    </div>
  );
}
```

**Why Zustand?**
- Simple API
- No boilerplate
- Good TypeScript support
- Small bundle size
- No Provider wrapper needed

### 3. React Router

**Routing**: Navigate between pages without reloading

**Setup**:
```typescript
// App.tsx
import { BrowserRouter, Routes, Route } from 'react-router-dom';

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<HomePage />} />
        <Route path="/login" element={<LoginPage />} />
        <Route path="/chat" element={<ChatPage />} />
        <Route path="/chat/:conversationId" element={<ChatPage />} />
      </Routes>
    </BrowserRouter>
  );
}
```

**Navigation**:
```typescript
import { useNavigate } from 'react-router-dom';

function LoginPage() {
  const navigate = useNavigate();

  const handleLogin = async () => {
    await login();
    navigate('/chat');  // Redirect to chat page
  };
}
```

**Reading URL parameters**:
```typescript
import { useParams } from 'react-router-dom';

function ChatPage() {
  const { conversationId } = useParams();
  // conversationId = "abc-123" from URL /chat/abc-123
}
```

### 4. Tailwind CSS

**What is Tailwind?**: Utility-first CSS framework

**Traditional CSS**:
```css
.button {
  background-color: blue;
  color: white;
  padding: 0.5rem 1rem;
  border-radius: 0.25rem;
}
```

**Tailwind CSS**:
```tsx
<button className="bg-blue-500 text-white px-4 py-2 rounded">
  Click me
</button>
```

**Common Tailwind Classes**:
```
Spacing:
  p-4     → padding: 1rem
  px-2    → padding-left/right: 0.5rem
  mt-4    → margin-top: 1rem
  gap-2   → gap: 0.5rem

Colors:
  bg-blue-500      → background-color: blue
  text-gray-700    → color: gray
  border-red-200   → border-color: light red

Layout:
  flex            → display: flex
  grid            → display: grid
  items-center    → align-items: center
  justify-between → justify-content: space-between

Sizing:
  w-full   → width: 100%
  h-screen → height: 100vh
  max-w-md → max-width: 28rem

Responsive:
  sm:text-lg    → @media (min-width: 640px) { font-size: 1.125rem }
  md:flex       → @media (min-width: 768px) { display: flex }
  lg:grid-cols-3 → @media (min-width: 1024px) { grid-columns: 3 }

Dark Mode:
  dark:bg-gray-800  → background in dark mode
  dark:text-white   → text color in dark mode
```

**Example Component**:
```tsx
function MessageBubble({ message, isUser }: MessageBubbleProps) {
  return (
    <div className={`
      flex
      ${isUser ? 'justify-end' : 'justify-start'}
      mb-4
    `}>
      <div className={`
        max-w-[80%]
        rounded-lg
        px-4
        py-3
        ${isUser
          ? 'bg-blue-500 text-white'
          : 'bg-gray-100 dark:bg-gray-800 text-gray-900 dark:text-white'
        }
      `}>
        <ReactMarkdown>{message.content}</ReactMarkdown>
      </div>
    </div>
  );
}
```

### 5. TypeScript Interfaces

**Why TypeScript?**: Catch errors before runtime

**Defining Types**:
```typescript
// types/index.ts

interface User {
  id: string;
  email: string;
  name: string;
  created_at: string;
}

interface Conversation {
  id: string;
  user_id: string;
  title: string;
  created_at: string;
  updated_at: string;
}

interface Message {
  id: string;
  conversation_id: string;
  role: 'user' | 'assistant';  // Union type - only these values
  content: string;
  model_used?: string;  // Optional field
  created_at: string;
}

interface ModelSelectionInfo {
  selectedModel: string;
  score: number;
  reason: string;
  alternatives: AlternativeResponse[];
}

interface AlternativeResponse {
  model: string;
  model_name: string;
  content: string;
  score: number;
  reason: string;
}
```

**Using Types**:
```typescript
function MessageBubble({ message }: { message: Message }) {
  // TypeScript knows message has: id, role, content, etc.
  // Autocomplete works!
  // Catches errors if you typo a property name

  return <div>{message.content}</div>;
}
```

**Type Safety Example**:
```typescript
const message: Message = {
  id: '123',
  role: 'user',
  content: 'Hello',
  // created_at missing - TypeScript error!
};

const role = message.role;
// TypeScript knows role is 'user' | 'assistant'
// Won't let you assign other values
```

---

## Backend Technologies Deep Dive

### 1. FastAPI Framework

**Why FastAPI?**
- Fast performance (as fast as Node.js)
- Automatic API documentation
- Type hints support
- Async support
- Easy to learn

**Basic API Example**:
```python
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

# Request body schema
class LoginRequest(BaseModel):
    email: str
    password: str

# Response schema
class LoginResponse(BaseModel):
    access_token: str
    user: dict

@app.post("/auth/login", response_model=LoginResponse)
async def login(request: LoginRequest):
    """Login endpoint"""

    # Validate credentials
    user = await get_user_by_email(request.email)

    if not user or not verify_password(request.password, user.password_hash):
        raise HTTPException(
            status_code=401,
            detail="Invalid credentials"
        )

    # Generate token
    token = create_jwt_token(user.id)

    return LoginResponse(
        access_token=token,
        user={"id": str(user.id), "email": user.email}
    )
```

**Path Parameters**:
```python
@app.get("/conversations/{conversation_id}")
async def get_conversation(conversation_id: str):
    """Get conversation by ID"""
    conversation = await db.get_conversation(conversation_id)
    return conversation
```

**Query Parameters**:
```python
@app.get("/conversations")
async def list_conversations(
    limit: int = 20,
    offset: int = 0
):
    """List conversations with pagination"""
    conversations = await db.list_conversations(limit, offset)
    return conversations
```

**Dependency Injection**:
```python
from fastapi import Depends

async def get_current_user(token: str = Depends(oauth2_scheme)):
    """Dependency to get current user from token"""
    payload = decode_jwt_token(token)
    user = await db.get_user(payload["user_id"])
    return user

@app.get("/me")
async def get_me(current_user: User = Depends(get_current_user)):
    """Get current user info (requires authentication)"""
    return current_user
```

**Automatic API Docs**:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### 2. Pydantic Models

**What is Pydantic?**: Data validation using Python type hints

**Basic Model**:
```python
from pydantic import BaseModel, EmailStr, Field
from datetime import datetime

class UserCreate(BaseModel):
    email: EmailStr  # Validates email format
    password: str = Field(..., min_length=8)
    name: str

class UserResponse(BaseModel):
    id: str
    email: str
    name: str
    created_at: datetime

    class Config:
        from_attributes = True  # Allow creating from SQLAlchemy models
```

**Validation**:
```python
# Valid
user = UserCreate(
    email="user@example.com",
    password="password123",
    name="John"
)

# Invalid - raises ValidationError
user = UserCreate(
    email="not-an-email",  # Invalid email
    password="123",        # Too short
    name="John"
)
```

**Custom Validators**:
```python
from pydantic import validator

class UserCreate(BaseModel):
    email: str
    password: str

    @validator('password')
    def password_strength(cls, v):
        if len(v) < 8:
            raise ValueError('Password must be at least 8 characters')
        if not any(c.isupper() for c in v):
            raise ValueError('Password must contain uppercase letter')
        return v
```

### 3. Async/Await Programming

**Why Async?**: Handle multiple tasks concurrently without threading

**Synchronous (Blocking)**:
```python
def slow_operation():
    time.sleep(2)  # Blocks entire program
    return "Done"

result1 = slow_operation()  # Wait 2 seconds
result2 = slow_operation()  # Wait 2 more seconds
# Total: 4 seconds
```

**Asynchronous (Non-blocking)**:
```python
async def slow_operation():
    await asyncio.sleep(2)  # Doesn't block, can do other things
    return "Done"

# Run concurrently
results = await asyncio.gather(
    slow_operation(),  # Both run
    slow_operation()   # at same time
)
# Total: 2 seconds
```

**Real Example - Query Multiple Models**:
```python
async def query_model(model: str, prompt: str) -> str:
    """Query a single AI model"""
    response = await groq_client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.choices[0].message.content

async def query_all_models(prompt: str):
    """Query all 6 models in parallel"""

    models = [
        "llama-3.3-70b-versatile",
        "llama-3.1-8b-instant",
        "qwen/qwen3-32b",
        # ... more models
    ]

    # Run all queries concurrently
    responses = await asyncio.gather(*[
        query_model(model, prompt) for model in models
    ])

    return responses
```

**Database Async Operations**:
```python
from sqlalchemy.ext.asyncio import AsyncSession

async def create_message(
    db: AsyncSession,
    conversation_id: str,
    content: str
):
    """Create message in database"""

    message = Message(
        id=uuid4(),
        conversation_id=conversation_id,
        role=MessageRole.USER,
        content=content
    )

    db.add(message)
    await db.commit()  # Async commit
    await db.refresh(message)  # Reload from DB

    return message
```

### 4. WebSocket Implementation

**Backend WebSocket Handler**:
```python
from fastapi import WebSocket, WebSocketDisconnect
from typing import Dict
import json

class ConnectionManager:
    """Manage WebSocket connections"""

    def __init__(self):
        self.active_connections: Dict[str, WebSocket] = {}

    async def connect(self, connection_id: str, websocket: WebSocket):
        await websocket.accept()
        self.active_connections[connection_id] = websocket

    def disconnect(self, connection_id: str):
        self.active_connections.pop(connection_id, None)

    async def send_message(self, connection_id: str, message: dict):
        websocket = self.active_connections.get(connection_id)
        if websocket:
            await websocket.send_json(message)

manager = ConnectionManager()

@app.websocket("/ws/chat")
async def websocket_endpoint(websocket: WebSocket):
    connection_id = str(uuid4())
    await manager.connect(connection_id, websocket)

    try:
        while True:
            # Receive message from client
            data = await websocket.receive_json()

            if data["type"] == "chat":
                # Process chat message
                user_message = data["message"]
                conversation_id = data["conversation_id"]

                # Stream AI response
                async for chunk in generate_ai_response(user_message):
                    await manager.send_message(connection_id, {
                        "type": "token",
                        "content": chunk
                    })

                # Send completion
                await manager.send_message(connection_id, {
                    "type": "done"
                })

            elif data["type"] == "ping":
                # Heartbeat
                await manager.send_message(connection_id, {
                    "type": "pong"
                })

    except WebSocketDisconnect:
        manager.disconnect(connection_id)
        print(f"Client {connection_id} disconnected")
```

**Message Types**:
```python
# From client
{
  "type": "chat",
  "message": "Hello",
  "conversation_id": "abc-123"
}

# To client - Progress
{
  "type": "evaluation_progress",
  "total_models": 6,
  "completed_models": 3
}

# To client - Model selection
{
  "type": "model_selection",
  "selected_model": "Llama 3.3 70B",
  "score": 9,
  "alternatives": [...]
}

# To client - Token
{
  "type": "token",
  "content": "H"
}

# To client - Done
{
  "type": "done"
}
```

### 5. SQLAlchemy ORM

**Defining Models**:
```python
from sqlalchemy import Column, String, DateTime, ForeignKey, Enum
from sqlalchemy.dialects.postgresql import UUID, JSONB
from sqlalchemy.orm import relationship
from datetime import datetime
import uuid

class User(Base):
    __tablename__ = "users"

    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    email = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    name = Column(String(255))
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    conversations = relationship("Conversation", back_populates="user")

class Conversation(Base):
    __tablename__ = "conversations"

    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    user_id = Column(UUID, ForeignKey("users.id"))
    title = Column(String(255), default="New Chat")
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    user = relationship("User", back_populates="conversations")
    messages = relationship("Message", back_populates="conversation")

class Message(Base):
    __tablename__ = "messages"

    id = Column(UUID, primary_key=True, default=uuid.uuid4)
    conversation_id = Column(UUID, ForeignKey("conversations.id"))
    role = Column(Enum(MessageRole))  # USER or ASSISTANT
    content = Column(String, nullable=False)
    model_used = Column(String)
    context_data = Column(JSONB)  # JSON field for flexible data
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationship
    conversation = relationship("Conversation", back_populates="messages")
```

**CRUD Operations**:
```python
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

# CREATE
async def create_conversation(db: AsyncSession, user_id: str, title: str):
    conversation = Conversation(
        user_id=user_id,
        title=title
    )
    db.add(conversation)
    await db.commit()
    await db.refresh(conversation)
    return conversation

# READ
async def get_conversation(db: AsyncSession, conversation_id: str):
    result = await db.execute(
        select(Conversation).where(Conversation.id == conversation_id)
    )
    return result.scalar_one_or_none()

# UPDATE
async def update_conversation_title(
    db: AsyncSession,
    conversation_id: str,
    new_title: str
):
    conversation = await get_conversation(db, conversation_id)
    conversation.title = new_title
    conversation.updated_at = datetime.utcnow()
    await db.commit()
    return conversation

# DELETE
async def delete_conversation(db: AsyncSession, conversation_id: str):
    conversation = await get_conversation(db, conversation_id)
    await db.delete(conversation)
    await db.commit()

# LIST with filters
async def list_user_conversations(
    db: AsyncSession,
    user_id: str,
    limit: int = 20
):
    result = await db.execute(
        select(Conversation)
        .where(Conversation.user_id == user_id)
        .order_by(Conversation.updated_at.desc())
        .limit(limit)
    )
    return result.scalars().all()
```

**Joins**:
```python
# Get conversation with all messages
result = await db.execute(
    select(Conversation)
    .options(selectinload(Conversation.messages))
    .where(Conversation.id == conversation_id)
)
conversation = result.scalar_one()

# Now conversation.messages is loaded
for message in conversation.messages:
    print(message.content)
```

---

## The AI Pipeline

### Multi-Model Evaluation System

This is the core feature we implemented - querying 6 AI models simultaneously and picking the best response.

#### Complete Flow

```python
async def stream_all_models_with_selection(
    user_prompt: str,
    messages: list,
    connection_id: str,
    conversation_id: str,
    is_guest: bool = False
):
    """
    Query ALL 6 models in parallel, have each self-score, select best response.

    Args:
        user_prompt: User's current question
        messages: Full conversation history
        connection_id: WebSocket connection ID
        conversation_id: Conversation UUID
        is_guest: Whether this is a guest user (skip database saves)
    """

    # Step 1: Initialize
    all_models = [
        "llama-3.3-70b-versatile",
        "llama-3.1-8b-instant",
        "meta-llama/llama-4-maverick-17b-128e-instruct",
        "meta-llama/llama-4-scout-17b-16e-instruct",
        "qwen/qwen3-32b",
        "moonshotai/kimi-k2-instruct"
    ]
    total_models = len(all_models)

    # Step 2: Send initial progress
    await manager.send_message(connection_id, {
        "type": "evaluation_progress",
        "total_models": total_models,
        "completed_models": 0,
        "status": "querying"
    })

    # Step 3: Prepare response storage
    responses = {}
    completed_count = 0

    # Step 4: Define collection function
    async def collect_and_score_response(model: str):
        """Collect response from one model and get its self-score"""
        nonlocal completed_count

        try:
            # 4a. Get model's response
            full_response = ""
            async for chunk in cloud_ai.generate_streaming_response(
                messages=messages,
                model=model,
                provider="groq"
            ):
                if "message" in chunk:
                    content = chunk["message"].get("content", "")
                    if content:
                        full_response += content

                if chunk.get("done", False):
                    break

            # 4b. Get self-score
            score_data = await get_self_score(
                model=model,
                prompt=user_prompt,
                response=full_response,
                provider="groq"
            )

            # 4c. Store response
            responses[model] = {
                'content': full_response,
                'score': score_data['score'],
                'reason': score_data['reason']
            }

            # 4d. Update progress
            completed_count += 1
            await manager.send_message(connection_id, {
                "type": "evaluation_progress",
                "total_models": total_models,
                "completed_models": completed_count,
                "status": "evaluating"
            })

        except Exception as e:
            logger.error(f"Error with model {model}: {str(e)}")
            responses[model] = {
                'content': "",
                'score': 0,
                'reason': f"Error: {str(e)}"
            }

    # Step 5: Run all queries in parallel
    await asyncio.gather(*[
        collect_and_score_response(model) for model in all_models
    ])

    # Step 6: Select winner
    valid_responses = {
        model: data for model, data in responses.items()
        if data['content'] and data['score'] > 0
    }

    if not valid_responses:
        # All failed
        await manager.send_message(connection_id, {
            "type": "error",
            "message": "All models failed to respond"
        })
        return

    # Pick highest scoring model
    best_model = max(
        valid_responses.keys(),
        key=lambda m: valid_responses[m]['score']
    )
    best_response = valid_responses[best_model]

    # Step 7: Prepare alternatives
    alternatives = [
        {
            "model": model,
            "model_name": AVAILABLE_MODELS[model]["name"],
            "content": data['content'],
            "score": data['score'],
            "reason": data['reason']
        }
        for model, data in valid_responses.items()
        if model != best_model
    ]

    # Step 8: Send model selection info
    message_id = str(uuid4())
    await manager.send_message(connection_id, {
        "type": "model_selection",
        "selected_model": AVAILABLE_MODELS[best_model]["name"],
        "model_key": best_model,
        "score": best_response['score'],
        "reason": best_response['reason'],
        "alternatives": alternatives,
        "message_id": message_id
    })

    # Step 9: Stream winner's response
    content = best_response['content']
    for char in content:
        await manager.send_message(connection_id, {
            "type": "token",
            "content": char
        })
        await asyncio.sleep(0.01)  # Small delay for streaming effect

    # Step 10: Send completion
    await manager.send_message(connection_id, {
        "type": "done"
    })

    # Step 11: Save to database (skip for guests)
    if not is_guest:
        async with AsyncSessionLocal() as db:
            new_message = Message(
                id=uuid.UUID(message_id),
                conversation_id=uuid.UUID(conversation_id),
                role=MessageRole.ASSISTANT,
                content=content,
                model_used=best_model,
                context_data={
                    "self_score": best_response['score'],
                    "score_reason": best_response['reason'],
                    "models_compared": list(valid_responses.keys()),
                    "all_scores": {
                        m: valid_responses[m]['score']
                        for m in valid_responses
                    },
                    "alternatives": alternatives
                }
            )
            db.add(new_message)
            await db.commit()
```

#### Self-Scoring Function

```python
async def get_self_score(
    model: str,
    prompt: str,
    response: str,
    provider: str
) -> dict:
    """
    Ask the model to rate its own response on a scale of 1-10.

    Returns:
        {"score": int, "reason": str}
    """

    scoring_messages = [{
        "role": "user",
        "content": f"""On a scale of 1-10, rate how well the following response answers this question:

Question: {prompt}
Response: {response}

Provide ONLY a JSON response in this exact format (no markdown, no code blocks):
{{"score": <number from 1-10>, "reason": "<brief 1-sentence explanation>"}}"""
    }]

    try:
        # Get scoring response
        full_score_response = ""
        async for chunk in cloud_ai.generate_streaming_response(
            messages=scoring_messages,
            model=model,
            provider=provider
        ):
            if "message" in chunk:
                content = chunk["message"].get("content", "")
                if content:
                    full_score_response += content

            if chunk.get("done", False):
                break

        # Parse JSON (handle markdown code blocks)
        import re
        json_match = re.search(
            r'\{[^}]*"score"[^}]*\}',
            full_score_response
        )

        if json_match:
            score_data = json.loads(json_match.group())
            return {
                "score": int(score_data.get("score", 5)),
                "reason": score_data.get("reason", "Self-evaluation")
            }

        # Fallback: try to extract just the number
        number_match = re.search(r'(\d+)', full_score_response)
        if number_match:
            return {
                "score": int(number_match.group(1)),
                "reason": "Self-evaluation"
            }

        # Default score
        return {"score": 5, "reason": "Unable to parse self-score"}

    except Exception as e:
        logger.error(f"Error getting self-score from {model}: {str(e)}")
        return {"score": 5, "reason": "Scoring error"}
```

#### Why This Approach?

**Benefits**:
1. **Best Quality**: Always get the highest quality response
2. **Transparency**: User sees which model won and why
3. **Options**: User can view alternative responses
4. **Fast**: Parallel execution (6 models in ~3 seconds instead of ~18 seconds sequential)
5. **Self-aware**: Models evaluate their own responses

**Tradeoffs**:
1. **Cost**: 12 API calls per message (6 responses + 6 scores)
2. **Complexity**: More complex code than single-model
3. **Latency**: Slightly slower than single fastest model

---

## Key Files Explained

### Backend Files

#### 1. `backend/services/websocket_service/main.py`

**Purpose**: Handles real-time chat communication

**Key Functions**:
- `websocket_endpoint()`: WebSocket connection handler
- `stream_all_models_with_selection()`: Multi-model evaluation
- `get_self_score()`: Model self-scoring

**Lines of Interest**:
- Lines 132-194: `get_self_score()` function
- Lines 197-414: `stream_all_models_with_selection()` function
- Lines 641-701: WebSocket message handler
- Lines 617-634: Connection manager

#### 2. `backend/shared/database/models.py`

**Purpose**: SQLAlchemy database models

**Models**:
- `User`: User accounts
- `Conversation`: Chat conversations
- `Message`: Individual messages

**Key Features**:
- UUID primary keys
- Relationships between tables
- JSONB fields for flexible data

#### 3. `backend/shared/config/settings.py`

**Purpose**: Application configuration

**Contents**:
- Environment variables
- Database URL
- Redis URL
- API keys
- CORS settings

#### 4. `backend/services/user_service/main.py`

**Purpose**: User authentication

**Endpoints**:
- `POST /auth/register`: Create account
- `POST /auth/login`: Login
- `GET /me`: Get current user

**Key Features**:
- Password hashing (bcrypt)
- JWT token generation
- Token validation

#### 5. `backend/services/conversation_service/main.py`

**Purpose**: Conversation management

**Endpoints**:
- `POST /conversations`: Create conversation
- `GET /conversations`: List conversations
- `GET /conversations/{id}`: Get conversation
- `DELETE /conversations/{id}`: Delete conversation
- `GET /conversations/{id}/messages`: Get messages

### Frontend Files

#### 1. `frontend/src/components/organisms/ChatInterface.tsx`

**Purpose**: Main chat UI component

**Responsibilities**:
- Display messages
- Handle WebSocket messages
- Show progress indicators
- Manage streaming state

**Key Hooks**:
- `useState` for local state
- `useEffect` for WebSocket setup
- `useChatStore` for global state

**Lines of Interest**:
- Lines 28-47: State declarations
- Lines 68-84: WebSocket message handlers
- Lines 238-258: Progress indicator UI
- Lines 153-175: Send message handler

#### 2. `frontend/src/components/molecules/MessageBubble.tsx`

**Purpose**: Display individual messages

**Features**:
- User vs AI message styling
- Markdown rendering
- Code syntax highlighting
- Model info tooltip
- Alternatives expansion

**Lines of Interest**:
- Lines 10-25: Props interface
- Lines 32-33: State
- Lines 153-154: Model badge with score
- Lines 168-237: Alternatives section

#### 3. `frontend/src/stores/chatStore.ts`

**Purpose**: Global state management

**State**:
- `messages`: All messages
- `conversations`: All conversations
- `currentConversation`: Active conversation

**Actions**:
- `addMessage()`
- `setMessages()`
- `setConversations()`
- `setCurrentConversation()`

#### 4. `frontend/src/api/websocketClient.ts`

**Purpose**: WebSocket connection management

**Methods**:
- `connect()`: Establish connection
- `disconnect()`: Close connection
- `send()`: Send message
- `onMessage()`: Message handler

**Features**:
- Auto-reconnect
- Heartbeat/ping-pong
- Message queuing

#### 5. `frontend/src/utils/GuestStorageManager.ts`

**Purpose**: Guest mode storage

**Methods**:
- `saveConversation()`
- `getConversations()`
- `saveMessage()`
- `getMessages()`

**Storage**: sessionStorage (cleared on tab close)

---

## Environment Variables

### Backend `.env`

```bash
# Database Configuration
DATABASE_URL=postgresql+asyncpg://chatengine:chatengine@postgres:5432/chatengine
# Format: postgresql+asyncpg://username:password@host:port/database

# Redis Configuration
REDIS_URL=redis://redis:6379/0
# Format: redis://host:port/database_number

# AI Provider Configuration
USE_CLOUD_AI=true
# Options: true (Groq API), false (local Ollama)

GROQ_API_KEY=gsk_your_api_key_here
# Get from: https://console.groq.com/keys

# JWT Configuration
JWT_SECRET=your-super-secret-key-change-this-in-production
# Random string for signing tokens
JWT_ALGORITHM=HS256
# Algorithm for JWT encoding
JWT_EXPIRATION_HOURS=720
# Token expiration (720 hours = 30 days)

# CORS Configuration
ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000
# Comma-separated list of allowed origins

# Application Settings
DEBUG=true
# Enable debug mode (detailed errors)
LOG_LEVEL=INFO
# Logging level: DEBUG, INFO, WARNING, ERROR

# File Upload Settings
MAX_FILE_SIZE=10485760
# Max file size in bytes (10MB)
ALLOWED_FILE_TYPES=image/jpeg,image/png,application/pdf
# Comma-separated MIME types

# Rate Limiting
RATE_LIMIT_ENABLED=true
RATE_LIMIT_PER_MINUTE=60
# Max requests per minute per user
```

### Frontend `.env`

```bash
# API Configuration
VITE_API_URL=http://localhost:8000
# Backend API base URL

VITE_WS_URL=ws://localhost:8005
# WebSocket server URL

# Feature Flags
VITE_ENABLE_GUEST_MODE=true
# Enable guest mode
VITE_ENABLE_FILE_UPLOAD=true
# Enable file uploads

# Analytics (Optional)
VITE_GOOGLE_ANALYTICS_ID=
# Google Analytics tracking ID
```

### Docker Compose `.env`

```bash
# PostgreSQL
POSTGRES_USER=chatengine
POSTGRES_PASSWORD=chatengine
POSTGRES_DB=chatengine

# Services
API_GATEWAY_PORT=8000
USER_SERVICE_PORT=8001
CONVERSATION_SERVICE_PORT=8002
MODEL_ROUTER_PORT=8003
INFERENCE_SERVICE_PORT=8004
WEBSOCKET_SERVICE_PORT=8005
FILE_SERVICE_PORT=8006
SEARCH_SERVICE_PORT=8007

# Frontend
FRONTEND_PORT=5173
```

---

## Deployment Considerations

### Production Checklist

#### 1. Security

**Environment Variables**:
```bash
# Change these in production!
JWT_SECRET=<generate-random-256-bit-key>
DATABASE_URL=<production-database-url>
GROQ_API_KEY=<your-production-key>
```

**CORS**:
```python
# Only allow your domain
ALLOWED_ORIGINS=https://yourdomain.com
```

**HTTPS**:
- Use SSL certificates (Let's Encrypt)
- Redirect HTTP to HTTPS
- Secure cookies

**Password Hashing**:
```python
# Already using bcrypt - good!
from passlib.context import CryptContext
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
```

#### 2. Database

**Use Managed Service**:
- AWS RDS (PostgreSQL)
- Google Cloud SQL
- DigitalOcean Managed Database
- Heroku Postgres

**Backups**:
```bash
# Automated daily backups
pg_dump chatengine > backup_$(date +%Y%m%d).sql
```

**Connection Pooling**:
```python
# In production, use connection pool
engine = create_async_engine(
    DATABASE_URL,
    pool_size=20,
    max_overflow=10
)
```

#### 3. Redis

**Use Managed Service**:
- Redis Cloud
- AWS ElastiCache
- DigitalOcean Managed Redis

**Persistence**:
```bash
# Enable AOF (Append Only File)
appendonly yes
appendfsync everysec
```

#### 4. Frontend Deployment

**Build for Production**:
```bash
npm run build
# Creates optimized ./dist folder
```

**Deploy to**:
- **Vercel**: Automatic builds from Git
- **Netlify**: CDN + auto builds
- **AWS S3 + CloudFront**: Static hosting
- **Nginx**: Self-hosted

**Environment Variables**:
```bash
VITE_API_URL=https://api.yourdomain.com
VITE_WS_URL=wss://ws.yourdomain.com
```

#### 5. Backend Deployment

**Containerize**:
```dockerfile
# Production Dockerfile
FROM python:3.11-slim

WORKDIR /app

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy code
COPY . .

# Run with Gunicorn
CMD ["gunicorn", "main:app", "-w", "4", "-k", "uvicorn.workers.UvicornWorker", "--bind", "0.0.0.0:8000"]
```

**Deploy to**:
- **AWS ECS/Fargate**: Container orchestration
- **Google Cloud Run**: Serverless containers
- **DigitalOcean App Platform**: PaaS
- **Heroku**: PaaS
- **Kubernetes**: Self-managed orchestration

**Load Balancer**:
```
         ┌──────────────┐
         │ Load Balancer│
         └──────┬───────┘
                │
    ┌───────────┼───────────┐
    │           │           │
┌───▼───┐   ┌───▼───┐   ┌───▼───┐
│Server1│   │Server2│   │Server3│
└───────┘   └───────┘   └───────┘
```

#### 6. Monitoring

**Logging**:
```python
import structlog

logger = structlog.get_logger()
logger.info("user_login", user_id=user.id, ip=request.client.host)
```

**Metrics**:
- Response times
- Error rates
- API usage
- Database queries

**Tools**:
- Sentry (error tracking)
- DataDog (monitoring)
- New Relic (APM)
- Grafana + Prometheus (metrics)

#### 7. Scaling

**Horizontal Scaling**:
```yaml
# docker-compose.yml
services:
  websocket-service:
    image: chatengine-websocket
    deploy:
      replicas: 3  # Run 3 instances
```

**Caching Strategy**:
```python
# Cache user data
@cache(expire=3600)
async def get_user(user_id: str):
    return await db.get_user(user_id)
```

**Database Optimization**:
```sql
-- Add indexes
CREATE INDEX idx_messages_conversation_id ON messages(conversation_id);
CREATE INDEX idx_conversations_user_id ON conversations(user_id);
```

#### 8. CI/CD Pipeline

**GitHub Actions Example**:
```yaml
# .github/workflows/deploy.yml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2

      - name: Build Docker images
        run: docker-compose build

      - name: Run tests
        run: docker-compose run backend pytest

      - name: Deploy to production
        run: ./deploy.sh
```

---

## Learning Path

If you want to build projects like this, here's a structured learning path:

### Phase 1: Foundations (8 weeks)

**Week 1-2: HTML & CSS**
- Learn: Structure and styling
- Practice: Build 3 static websites
- Resources: MDN Web Docs, freeCodeCamp

**Week 3-6: JavaScript**
- Learn: Variables, functions, arrays, objects
- Practice: Build interactive components
- Resources: javascript.info, Eloquent JavaScript

**Week 7-8: Git & Command Line**
- Learn: Version control, terminal commands
- Practice: Manage projects with Git
- Resources: Git Book, Command Line Crash Course

### Phase 2: Frontend (8 weeks)

**Week 9-12: React**
- Learn: Components, props, state, hooks
- Practice: Build 3 React apps
- Resources: react.dev, Scrimba

**Week 13-14: TypeScript**
- Learn: Types, interfaces, generics
- Practice: Convert JS projects to TS
- Resources: TypeScript Handbook

**Week 15-16: Advanced React**
- Learn: Context, custom hooks, performance
- Practice: Build full-featured app
- Resources: React docs, Kent C. Dodds blog

### Phase 3: Backend (8 weeks)

**Week 17-20: Python**
- Learn: Syntax, functions, classes, async
- Practice: Build CLI tools, scripts
- Resources: Python.org tutorial, Real Python

**Week 21-24: FastAPI & Databases**
- Learn: REST APIs, SQL, ORMs
- Practice: Build API backends
- Resources: FastAPI docs, SQLAlchemy docs

### Phase 4: Advanced Topics (8 weeks)

**Week 25-26: Docker**
- Learn: Containers, images, compose
- Practice: Containerize projects
- Resources: Docker docs, Docker Mastery course

**Week 27-28: WebSockets**
- Learn: Real-time communication
- Practice: Build chat app
- Resources: WebSocket MDN, FastAPI WebSocket docs

**Week 29-30: Authentication**
- Learn: JWT, OAuth, security
- Practice: Add auth to projects
- Resources: JWT.io, OWASP

**Week 31-32: Testing & Deployment**
- Learn: Unit tests, integration tests, CI/CD
- Practice: Deploy production app
- Resources: pytest docs, GitHub Actions docs

### Phase 5: Projects (Ongoing)

**Build These**:
1. Todo app (CRUD basics)
2. Blog platform (auth, rich text)
3. E-commerce site (payments, inventory)
4. Chat application (real-time, WebSocket)
5. AI assistant (like this project!)

---

## Resources

### Official Documentation

**Frontend**:
- React: https://react.dev/learn
- TypeScript: https://www.typescriptlang.org/docs/
- Vite: https://vitejs.dev/guide/
- Tailwind CSS: https://tailwindcss.com/docs
- Zustand: https://github.com/pmndrs/zustand

**Backend**:
- FastAPI: https://fastapi.tiangolo.com/
- SQLAlchemy: https://docs.sqlalchemy.org/
- PostgreSQL: https://www.postgresql.org/docs/
- Redis: https://redis.io/docs/
- Pydantic: https://docs.pydantic.dev/

**DevOps**:
- Docker: https://docs.docker.com/
- Docker Compose: https://docs.docker.com/compose/

**AI**:
- Groq API: https://console.groq.com/docs/quickstart
- Groq Console: https://console.groq.com/

### Learning Platforms

**Interactive Courses**:
- freeCodeCamp: https://www.freecodecamp.org/
- Codecademy: https://www.codecademy.com/
- Scrimba: https://scrimba.com/
- Frontend Masters: https://frontendmasters.com/

**Video Tutorials**:
- Traversy Media (YouTube)
- Net Ninja (YouTube)
- Corey Schafer (Python/Django)
- Academind (React/Node)

**Books**:
- "Eloquent JavaScript" by Marijn Haverbeke
- "You Don't Know JS" series
- "Python Crash Course" by Eric Matthes
- "Designing Data-Intensive Applications" by Martin Kleppmann

### Community

**Forums**:
- Stack Overflow
- Reddit: r/webdev, r/reactjs, r/Python
- Dev.to
- Hashnode

**Discord Servers**:
- Reactiflux (React)
- Python Discord
- The Programmer's Hangout

---

## Project Architecture Diagrams

### Data Flow Diagram

```
┌─────────────┐
│   Browser   │
│  (Frontend) │
└──────┬──────┘
       │
       │ 1. User types message
       │
       ▼
┌─────────────────────────────────┐
│  React Component                │
│  - Capture input                │
│  - Update UI optimistically     │
└──────┬──────────────────────────┘
       │
       │ 2. Send via WebSocket
       │
       ▼
┌─────────────────────────────────┐
│  WebSocket Connection           │
│  ws://localhost:8005/ws/chat    │
└──────┬──────────────────────────┘
       │
       │ 3. JSON message
       │
       ▼
┌─────────────────────────────────┐
│  WebSocket Service (Backend)    │
│  - Receive message              │
│  - Check auth (guest/user)      │
└──────┬──────────────────────────┘
       │
       ├─────── Authenticated ─────┐
       │                           │
       ▼                           ▼
┌──────────────┐          ┌────────────────┐
│  PostgreSQL  │          │  Load History  │
│  Save User   │          │  from Database │
│  Message     │          └────────┬───────┘
└──────────────┘                   │
       │                           │
       └───────────┬───────────────┘
                   │
                   ▼
┌─────────────────────────────────────────────┐
│  stream_all_models_with_selection()         │
│  - Query 6 models in parallel               │
│  - Collect responses                        │
│  - Get self-scores                          │
└──────┬──────────────────────────────────────┘
       │
       │ 4. Send to Groq API
       │
       ▼
┌─────────────────────────────────┐
│  Groq Cloud AI                  │
│  - Process prompt               │
│  - Generate response            │
│  - Stream back                  │
└──────┬──────────────────────────┘
       │
       │ 5. Responses + Scores
       │
       ▼
┌─────────────────────────────────┐
│  Select Best Response           │
│  - Compare scores               │
│  - Pick winner                  │
│  - Prepare alternatives         │
└──────┬──────────────────────────┘
       │
       │ 6. Stream to client
       │
       ▼
┌─────────────────────────────────┐
│  WebSocket Service              │
│  - Send progress updates        │
│  - Send model selection         │
│  - Stream winning response      │
└──────┬──────────────────────────┘
       │
       │ 7. Real-time updates
       │
       ▼
┌─────────────────────────────────┐
│  Frontend                       │
│  - Display progress             │
│  - Show model badge             │
│  - Render markdown              │
│  - Enable alternatives view     │
└─────────────────────────────────┘
```

### Component Hierarchy

```
App
├── Router
│   ├── HomePage
│   ├── LoginPage
│   │   └── LoginForm
│   │       ├── Input
│   │       └── Button
│   └── ChatPage
│       ├── Navbar
│       │   ├── UserMenu
│       │   └── ThemeToggle
│       ├── Sidebar
│       │   ├── ConversationList
│       │   │   └── ConversationItem
│       │   └── NewChatButton
│       └── ChatInterface
│           ├── MessageList
│           │   └── MessageBubble
│           │       ├── ModelBadge
│           │       ├── MarkdownRenderer
│           │       └── AlternativesSection
│           ├── ProgressIndicator
│           └── MessageInput
│               ├── TextArea
│               ├── SendButton
│               └── FileUploadButton
```

---

## Conclusion

You've now learned about:
- **Frontend**: React, TypeScript, WebSocket, state management
- **Backend**: Python, FastAPI, async programming, databases
- **Infrastructure**: Docker, PostgreSQL, Redis
- **AI**: Multi-model evaluation, Groq API integration
- **Architecture**: Microservices, real-time communication

This ChatEngine project demonstrates modern web development practices including:
- Real-time communication (WebSocket)
- Scalable architecture (microservices)
- AI integration (multiple models)
- User authentication (JWT)
- Database management (PostgreSQL + ORM)
- Containerization (Docker)

Keep learning, keep building, and most importantly - have fun coding! 🚀

---

**Document Version**: 1.0
**Last Updated**: January 2026
**Project**: ChatEngine
**Author**: AI Assistant with Claude Code
