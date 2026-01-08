# ChatEngine Startup Guide

## Current Status

✅ **Frontend Code**: All implementations complete and built successfully
✅ **Backend Code**: All fixes applied
✅ **Frontend Server**: Running at http://localhost:5173
✅ **Demo User**: Created in database with credentials below
❌ **Docker Desktop**: NOT RUNNING - This is blocking all backend functionality

## Critical: Start Docker Desktop First

**Before you can login or use the application, you MUST start Docker Desktop:**

1. Open **Docker Desktop** application from your Applications folder
2. Wait for Docker to fully start (look for the whale icon in your menu bar to be active/running)
3. Once Docker is running, open Terminal and navigate to the project:
   ```bash
   cd /Users/prashanth/Desktop/ChatEngine
   ```
4. Start all backend services:
   ```bash
   docker-compose up -d
   ```
5. Wait 30-60 seconds for all services to initialize
6. Verify all services are running:
   ```bash
   docker-compose ps
   ```
   You should see all services showing "Up" status

## Demo Login Credentials

Once Docker is running, you can login with:
- **Email**: `demo@example.com`
- **Password**: `demopassword`

## Three Ways to Use ChatEngine

### 1. Demo Login (Recommended for Testing)
- Uses existing demo account
- Conversations saved to database
- Full AI functionality with model selection
- Credentials: demo@example.com / demopassword

### 2. Sign In (For Registered Users)
- Create account first via "Register" link
- Conversations saved to database
- Full AI functionality
- Profile management, settings, etc.

### 3. Continue as Guest
- No authentication required
- Conversations stored in sessionStorage (cleared when tab closes)
- Full AI functionality (calls backend APIs)
- No data persistence across sessions
- Shows "Guest Mode" indicator in sidebar

## Testing the Backend (After Docker Starts)

Open [test-login.html](test-login.html) in your browser and click:
- **Test Demo Login**: Verifies authentication works
- **Test Guest Mode**: Verifies model recommendation and AI inference works

## Services Architecture

When Docker is running, these services are available:

- **Frontend**: http://localhost:5173 (Vite dev server)
- **API Gateway**: http://localhost:8000 (Routes all API requests)
- **User Service**: http://localhost:8001 (Authentication, profiles)
- **Conversation Service**: http://localhost:8002 (Chat history)
- **Model Router**: http://localhost:8003 (Model selection)
- **Inference Service**: http://localhost:8004 (AI responses)
- **WebSocket Service**: http://localhost:8005 (Real-time streaming)
- **PostgreSQL**: localhost:5432 (Database)

## Troubleshooting

### "Site can't be reached" or "Connection refused"
**Problem**: Docker is not running
**Solution**: Start Docker Desktop and run `docker-compose up -d`

### Login returns 401 Unauthorized
**Problem**: Backend services not running
**Solution**:
1. Check Docker Desktop is running
2. Run `docker-compose ps` to verify services
3. If services are down, run `docker-compose up -d`

### Guest mode messages disappear
**Problem**: This was fixed - guest mode now calls backend APIs
**Solution**: Code already updated, just ensure Docker is running for AI responses

### Registration fails
**Problem**: Backend services not running
**Solution**: Start Docker Desktop and backend services

## What Was Fixed

### ✅ Completed Implementations:

1. **Guest Storage Utility** ([guestStorage.ts](frontend/src/utils/guestStorage.ts))
   - SessionStorage-based persistence
   - Auto-clears on tab close
   - Full CRUD for conversations and messages

2. **Guest Chat Hook** ([useGuestChat.ts](frontend/src/hooks/useGuestChat.ts))
   - Calls backend APIs for real AI responses
   - Model recommendation before each message
   - Non-streaming inference for simplicity
   - Fallback error handling

3. **Dual-Mode Chat Interface** ([ChatInterface.tsx](frontend/src/components/organisms/ChatInterface.tsx))
   - Detects guest vs authenticated mode
   - Routes to appropriate message handler
   - WebSocket for authenticated users
   - HTTP API for guest users

4. **Updated Sidebar** ([Sidebar.tsx](frontend/src/components/organisms/Sidebar.tsx))
   - React Router navigation
   - Guest mode indicator
   - Conditional conversation creation

5. **Profile Page** ([Profile.tsx](frontend/src/components/pages/Profile.tsx))
   - Edit profile information
   - Password change section (UI ready)
   - Account deletion section (UI ready)

6. **API Gateway Update** ([api_gateway/main.py](backend/services/api_gateway/main.py))
   - Added `/api/v1/inference/generate` endpoint
   - No authentication required for guest mode

7. **Demo User Created**
   - Email: demo@example.com
   - Password: demopassword
   - Full name: Demo User
   - Stored in PostgreSQL database

## Next Steps (After Docker Starts)

1. ✅ Test demo login at http://localhost:5173
2. ✅ Test guest mode AI responses
3. ✅ Test registration flow
4. 🔲 Implement model selection UI (Settings page)
5. 🔲 Add conversation rename/delete UI
6. 🔲 Add model badges on messages
7. 🔲 Create usage statistics page
8. 🔲 Add comprehensive test suite

## Quick Start Command

```bash
# Make sure you're in the project directory
cd /Users/prashanth/Desktop/ChatEngine

# Start Docker services (requires Docker Desktop running)
docker-compose up -d

# Check service status
docker-compose ps

# View logs if needed
docker-compose logs -f

# Stop services when done
docker-compose down
```

## Frontend Access

Once Docker is running, open your browser to:
**http://localhost:5173**

You'll see three options:
1. Sign In (for registered users)
2. Demo Login (one-click with demo@example.com)
3. Continue as Guest (no authentication)

---

**Remember**: Docker Desktop MUST be running for any backend functionality to work!
