# Chat Engine Developer Guide

Comprehensive guide for developers working on Chat Engine.

## Table of Contents
1. [Architecture Overview](#architecture-overview)
2. [Development Setup](#development-setup)
3. [Backend Development](#backend-development)
4. [Frontend Development](#frontend-development)
5. [Database Management](#database-management)
6. [Testing](#testing)
7. [Deployment](#deployment)

## Architecture Overview

### System Architecture

Chat Engine follows a microservices architecture with:
- **API Gateway**: Routes requests to appropriate services
- **Service Layer**: Independent microservices for each domain
- **Data Layer**: PostgreSQL + Redis
- **AI Layer**: Ollama for model serving

### Technology Stack

**Backend:**
- FastAPI (Python web framework)
- SQLAlchemy (ORM)
- PostgreSQL (Database)
- Redis (Cache & Pub/Sub)
- Alembic (Migrations)

**Frontend:**
- React 18
- TypeScript
- Vite (Build tool)
- Tailwind CSS
- Zustand (State management)
- React Query (Server state)

### Service Communication

```
Client -> API Gateway -> Microservices -> Database
                    |
                    -> WebSocket -> Real-time updates
```

## Development Setup

### Prerequisites

- Python 3.11+
- Node.js 20+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose
- Git

### Local Setup (Without Docker)

#### Backend Setup

1. **Create virtual environment**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Set up environment**
```bash
cp .env.example .env
# Edit .env with your local configuration
```

4. **Run migrations**
```bash
alembic upgrade head
```

5. **Start a service**
```bash
uvicorn backend.services.user_service.main:app --reload --port 8001
```

#### Frontend Setup

1. **Install dependencies**
```bash
cd frontend
npm install
```

2. **Set up environment**
```bash
cp .env.example .env
# Edit .env with API URLs
```

3. **Start development server**
```bash
npm run dev
```

### Docker Setup

```bash
# Start all services
docker-compose up -d

# View logs
docker-compose logs -f service-name

# Stop all services
docker-compose down

# Rebuild services
docker-compose up -d --build
```

## Backend Development

### Project Structure

```
backend/
├── services/           # Microservices
│   ├── api_gateway/
│   ├── user_service/
│   └── ...
├── shared/            # Shared code
│   ├── config/
│   ├── database/
│   ├── schemas/
│   └── utils/
├── alembic/           # Migrations
└── tests/             # Tests
```

### Creating a New Service

1. **Create service directory**
```bash
mkdir -p backend/services/new_service/{routes,middleware,dependencies}
```

2. **Create main.py**
```python
from fastapi import FastAPI

app = FastAPI(title="New Service")

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
```

3. **Add to docker-compose.yml**

4. **Update API Gateway routes**

### Database Models

#### Creating a Model

```python
from backend.shared.database.base import Base
from sqlalchemy import Column, String, DateTime
from sqlalchemy.dialects.postgresql import UUID
import uuid

class NewModel(Base):
    __tablename__ = "new_models"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    name = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
```

#### Creating a Migration

```bash
# Auto-generate migration
alembic revision --autogenerate -m "Add new model"

# Review generated migration in alembic/versions/

# Apply migration
alembic upgrade head

# Rollback migration
alembic downgrade -1
```

### API Schemas

#### Request/Response Models

```python
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime

class ItemCreate(BaseModel):
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = None

class ItemResponse(BaseModel):
    id: str
    name: str
    description: Optional[str]
    created_at: datetime

    class Config:
        from_attributes = True
```

### Error Handling

```python
from fastapi import HTTPException, status

# Raise HTTP exceptions
raise HTTPException(
    status_code=status.HTTP_404_NOT_FOUND,
    detail="Item not found"
)

# Custom exception handler
@app.exception_handler(ValueError)
async def value_error_handler(request, exc):
    return JSONResponse(
        status_code=400,
        content={"detail": str(exc)}
    )
```

### Logging

```python
from backend.shared.utils import get_logger

logger = get_logger(__name__)

# Structured logging
logger.info("user_created", user_id=user.id, email=user.email)
logger.error("database_error", error=str(e), query=query)
```

## Frontend Development

### Project Structure

```
frontend/src/
├── components/     # React components
│   ├── atoms/
│   ├── molecules/
│   └── organisms/
├── stores/        # Zustand stores
├── api/           # API client
├── types/         # TypeScript types
├── hooks/         # Custom hooks
└── utils/         # Utilities
```

### Creating Components

#### Atomic Design Pattern

**Atoms** (Basic elements)
```tsx
// Button.tsx
interface ButtonProps {
  children: React.ReactNode;
  onClick?: () => void;
  variant?: 'primary' | 'secondary';
}

export const Button: React.FC<ButtonProps> = ({
  children,
  onClick,
  variant = 'primary'
}) => {
  return (
    <button
      onClick={onClick}
      className={`px-4 py-2 rounded ${variant === 'primary' ? 'bg-blue-600' : 'bg-gray-600'}`}
    >
      {children}
    </button>
  );
};
```

**Molecules** (Simple composites)
```tsx
// SearchBar.tsx
export const SearchBar: React.FC = () => {
  const [query, setQuery] = useState('');

  return (
    <div className="flex gap-2">
      <Input value={query} onChange={(e) => setQuery(e.target.value)} />
      <Button onClick={() => handleSearch(query)}>Search</Button>
    </div>
  );
};
```

**Organisms** (Complex components)
```tsx
// UserProfile.tsx
export const UserProfile: React.FC = () => {
  const { user } = useAuthStore();

  return (
    <div>
      <Avatar src={user.avatar} />
      <UserInfo user={user} />
      <ActionButtons />
    </div>
  );
};
```

### State Management

#### Zustand Store

```tsx
import { create } from 'zustand';

interface AppState {
  count: number;
  increment: () => void;
  decrement: () => void;
}

export const useAppStore = create<AppState>((set) => ({
  count: 0,
  increment: () => set((state) => ({ count: state.count + 1 })),
  decrement: () => set((state) => ({ count: state.count - 1 })),
}));

// Usage
const { count, increment } = useAppStore();
```

#### React Query

```tsx
import { useQuery, useMutation } from '@tanstack/react-query';
import { apiClient } from '../api/client';

// Fetch data
const { data, isLoading, error } = useQuery({
  queryKey: ['conversations'],
  queryFn: () => apiClient.getConversations(),
});

// Mutate data
const mutation = useMutation({
  mutationFn: (data) => apiClient.createConversation(data),
  onSuccess: () => {
    queryClient.invalidateQueries(['conversations']);
  },
});
```

### WebSocket Integration

```tsx
import { useEffect } from 'react';
import { wsClient } from '../api/websocket';

export const useWebSocket = () => {
  useEffect(() => {
    wsClient.connect();

    const unsubscribe = wsClient.onMessage((message) => {
      console.log('Received:', message);
    });

    return () => {
      unsubscribe();
      wsClient.disconnect();
    };
  }, []);
};
```

## Testing

### Backend Tests

#### Unit Tests

```python
import pytest
from backend.services.user_service.main import app
from fastapi.testclient import TestClient

client = TestClient(app)

def test_register_user():
    response = client.post("/register", json={
        "email": "test@example.com",
        "password": "securepassword123"
    })
    assert response.status_code == 201
    assert "id" in response.json()
```

#### Integration Tests

```python
@pytest.mark.asyncio
async def test_create_conversation():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        response = await ac.post(
            "/conversations",
            json={"title": "Test Conversation"}
        )
    assert response.status_code == 201
```

### Frontend Tests

#### Component Tests

```tsx
import { render, screen } from '@testing-library/react';
import { Button } from './Button';

test('renders button with text', () => {
  render(<Button>Click me</Button>);
  expect(screen.getByText('Click me')).toBeInTheDocument();
});
```

#### Integration Tests

```tsx
import { renderHook, act } from '@testing-library/react';
import { useChatStore } from './chatStore';

test('adds message to store', () => {
  const { result } = renderHook(() => useChatStore());

  act(() => {
    result.current.addMessage({
      id: '1',
      content: 'Hello',
      role: 'user',
    });
  });

  expect(result.current.messages).toHaveLength(1);
});
```

## Best Practices

### Code Style

- **Python**: Follow PEP 8, use Black for formatting
- **TypeScript**: Use ESLint, Prettier
- **Naming**: Use descriptive names, avoid abbreviations
- **Comments**: Explain "why", not "what"

### Security

- Never commit secrets to Git
- Use environment variables
- Validate all user input
- Implement rate limiting
- Use HTTPS in production

### Performance

- Use database indexes
- Implement caching (Redis)
- Optimize queries (N+1 problem)
- Lazy load components
- Memoize expensive calculations

### Error Handling

- Log all errors
- Provide meaningful error messages
- Handle edge cases
- Implement retry logic
- Use proper HTTP status codes

## Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for production deployment.

## Contributing

1. Create a feature branch
2. Write tests
3. Follow code style
4. Update documentation
5. Submit pull request

---

**Happy Coding!** 💻
