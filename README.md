# Chat Engine - Advanced Multi-Model AI Chat

An advanced, hyper-responsive chat engine with intelligent model routing, real-time streaming, and comprehensive features inspired by leading AI chat platforms.

## Features

- **Intelligent Model Routing**: Automatically selects the best AI model based on query characteristics
- **Real-time Streaming**: Token-by-token response streaming via WebSockets
- **Multi-turn Conversations**: Full context retention across conversation history
- **Markdown & Code Support**: Rich text rendering with syntax highlighting for 200+ languages
- **File Upload**: Support for images, PDFs, and documents
- **Microservices Architecture**: Scalable, independently deployable services
- **Modern UI**: Clean, responsive interface with dark mode support

## Architecture

### Backend Services
- **API Gateway** (Port 8000): Main entry point for all requests
- **User Service** (Port 8001): Authentication and user management
- **Conversation Service** (Port 8002): Chat history and messages
- **Model Router** (Port 8003): Intelligent model selection
- **Inference Service** (Port 8004): AI model inference via Ollama
- **WebSocket Service** (Port 8005): Real-time streaming
- **File Service** (Port 8006): File upload and processing
- **Search Service** (Port 8007): Web search integration

### Frontend
- **React 18** with TypeScript
- **Vite** for fast builds
- **Tailwind CSS** for styling
- **Zustand** for state management
- **React Query** for server state

### Infrastructure
- **PostgreSQL**: Primary database
- **Redis**: Caching and pub/sub
- **Ollama**: AI model serving
- **Docker Compose**: Local development environment

## Quick Start

### 🚀 Want Real AI in 5 Minutes?

**NEW:** Skip the hassle of downloading models locally. Use free cloud AI instead!

👉 **Follow the [QUICK_START.md](QUICK_START.md) guide** to enable real AI with Groq (free, fast, no downloads)

Or continue below for the traditional Ollama setup...

### Prerequisites
- Docker and Docker Compose
- Git

### Installation

1. **Clone the repository**
```bash
git clone <repository-url>
cd ChatEngine
```

2. **Set up environment variables**
```bash
cp .env.template .env
# Edit .env and add your actual API keys
# ⚠️ NEVER commit .env to Git! It contains secrets.
# See SECURITY.md for more information
```

**Get your Groq API key** (free):
- Visit https://console.groq.com/keys
- Sign up for a free account
- Create a new API key
- Add it to your `.env` file

3. **Start all services**
```bash
docker-compose up -d
```

4. **Run database migrations**
```bash
docker-compose exec api-gateway alembic upgrade head
```

5. **Choose Your AI Provider**

   **Option A: Use Cloud AI (Recommended - No Downloads)**
   - See [QUICK_START.md](QUICK_START.md) for detailed instructions
   - Get a free Groq API key in 2 minutes
   - Edit `.env` and set `USE_CLOUD_AI=true`
   - Add your `GROQ_API_KEY`
   - Restart services: `docker-compose restart`

   **Option B: Use Local AI (Ollama - Requires Downloads)**
   ```bash
   # This will download ~40GB for llama3.3:70b
   docker-compose exec ollama ollama pull llama3.3:70b
   ```

6. **Access the application**
- Frontend: http://localhost:5173
- API Gateway: http://localhost:8000
- API Docs: http://localhost:8000/docs

### Demo Account
- Email: `demo@example.com`
- Password: `demopassword`

Or click **"Continue as Guest"** to try without signing up!

## Development

### Backend Development

1. **Install dependencies**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

2. **Run a service locally**
```bash
# Set environment variables
export DATABASE_URL=postgresql+asyncpg://chatengine:chatengine@localhost:5432/chatengine
export REDIS_URL=redis://localhost:6379/0

# Run service
uvicorn backend.services.user_service.main:app --reload --port 8001
```

3. **Run tests**
```bash
pytest
```

### Frontend Development

1. **Install dependencies**
```bash
cd frontend
npm install
```

2. **Run development server**
```bash
npm run dev
```

3. **Run tests**
```bash
npm run test
```

4. **Build for production**
```bash
npm run build
```

## Project Structure

```
ChatEngine/
├── backend/
│   ├── services/
│   │   ├── api_gateway/
│   │   ├── user_service/
│   │   ├── conversation_service/
│   │   ├── model_router/
│   │   ├── inference_service/
│   │   ├── websocket_service/
│   │   ├── file_service/
│   │   └── search_service/
│   ├── shared/
│   │   ├── config/
│   │   ├── database/
│   │   ├── schemas/
│   │   └── utils/
│   ├── alembic/
│   ├── requirements.txt
│   └── Dockerfile
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   ├── stores/
│   │   ├── api/
│   │   ├── types/
│   │   └── App.tsx
│   ├── package.json
│   └── Dockerfile
├── docs/
│   ├── PRD.md
│   ├── USER_GUIDE.md
│   ├── DEVELOPER_GUIDE.md
│   └── TROUBLESHOOTING.md
├── docker-compose.yml
└── README.md
```

## Available Models

The system supports multiple open-source AI models:

- **Llama 3.3 70B**: High-quality general purpose
- **Code Llama 34B**: Code generation and debugging
- **Mistral 7B**: Fast, balanced performance
- **Mixtral 8x7B**: Mixture of experts
- **Phi-3**: Lightweight, quick responses

Models are automatically selected based on query characteristics, or you can manually select them in the UI.

## API Documentation

Interactive API documentation is available at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

## Configuration

### Backend Configuration

Edit `backend/.env` to configure:
- Database connection
- Redis connection
- AI model settings
- File upload limits
- Rate limiting
- Security settings

### Frontend Configuration

Edit `frontend/.env` to configure:
- API base URL
- WebSocket URL

## Testing

### Backend Tests
```bash
cd backend
pytest -v --cov=backend
```

### Frontend Tests
```bash
cd frontend
npm run test
```

## Deployment

See [DEPLOYMENT.md](docs/DEPLOYMENT.md) for production deployment instructions.

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Write tests
5. Submit a pull request

## License

This project is licensed under the MIT License.

## Support

For issues and questions:
- Create an issue on GitHub
- Check the [Troubleshooting Guide](docs/TROUBLESHOOTING.md)
- Review the [Developer Guide](docs/DEVELOPER_GUIDE.md)

## Acknowledgments

Built with:
- FastAPI
- React
- PostgreSQL
- Redis
- Ollama
- And many other open-source projects

---

**Chat Engine v1.0.0**
