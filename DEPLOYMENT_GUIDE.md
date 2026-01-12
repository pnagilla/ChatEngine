# ChatEngine Deployment Guide

Complete step-by-step guide to deploy ChatEngine to production.

## Prerequisites ✅

- [x] Neon account (PostgreSQL database)
- [x] Render account (Backend hosting)
- [x] Vercel account (Frontend hosting)
- [x] Groq API key

---

## Architecture Overview

```
┌─────────────────────────────────────────────────────────┐
│                    VERCEL (Frontend)                    │
│              chatengine.vercel.app                      │
└────────────────────┬────────────────────────────────────┘
                     │
                     │ HTTPS
                     │
┌────────────────────▼────────────────────────────────────┐
│                 RENDER (Backend)                        │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐ │
│  │ API Gateway  │  │  WebSocket   │  │ User Service │ │
│  │   :8000      │  │   :8005      │  │   :8001      │ │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘ │
│         │                  │                  │          │
│         └──────────────────┼──────────────────┘          │
└────────────────────────────┼─────────────────────────────┘
                             │
                             │
┌────────────────────────────▼─────────────────────────────┐
│              NEON (PostgreSQL Database)                  │
│           ep-xxx.region.aws.neon.tech                   │
└──────────────────────────────────────────────────────────┘
```

---

## Step 1: Deploy PostgreSQL Database to Neon

### 1.1 Create Neon Project

1. Go to https://console.neon.tech/
2. Click **"Create a project"**
3. Settings:
   - **Project name**: `chatengine-db`
   - **Region**: US East (Ohio) or closest to you
   - **PostgreSQL version**: 15
   - **Compute size**: Leave default (0.25 CU - free tier)
4. Click **"Create project"**

### 1.2 Get Connection String

1. In your Neon project dashboard, click **"Connection Details"**
2. Copy the connection string (looks like):
   ```
   postgresql://username:password@ep-xxx-xxx-xxx.us-east-2.aws.neon.tech/neondb?sslmode=require
   ```

3. **IMPORTANT**: Modify it for asyncpg:
   ```
   # Original:
   postgresql://username:password@ep-xxx.us-east-2.aws.neon.tech/neondb?sslmode=require

   # Change to:
   postgresql+asyncpg://username:password@ep-xxx.us-east-2.aws.neon.tech/neondb?sslmode=require
   ```
   Just add `+asyncpg` after `postgresql`

4. **Save this connection string** - you'll need it for all Render services

### 1.3 Test Connection (Optional)

```bash
# Using psql (if installed)
psql "postgresql://username:password@ep-xxx.us-east-2.aws.neon.tech/neondb?sslmode=require"
```

---

## Step 2: Deploy Backend Services to Render

You need to deploy **4 services**. We'll do them one by one.

### 2.1 Deploy WebSocket Service

1. **Go to Render Dashboard**: https://dashboard.render.com/
2. Click **"New +"** → **"Web Service"**
3. **Connect Repository**:
   - Click "Connect GitHub"
   - Select repository: `pnagilla/ChatEngine`
   - Click "Connect"

4. **Service Configuration**:
   ```
   Name: chatengine-websocket
   Region: Oregon (US West) or closest to you
   Branch: main
   Root Directory: backend
   Runtime: Docker
   ```

5. **Build Settings**:
   ```
   Dockerfile Path: backend/Dockerfile
   Docker Context: backend
   Docker Command: uvicorn backend.services.websocket_service.main:app --host 0.0.0.0 --port 8005
   ```

6. **Plan**: Free

7. **Environment Variables** (Click "Add Environment Variable"):
   ```
   DATABASE_URL=postgresql+asyncpg://your-neon-connection-string
   REDIS_URL=redis://red-xxx.render.com:6379
   USE_CLOUD_AI=true
   CLOUD_AI_PROVIDER=groq
   GROQ_API_KEY=your-groq-api-key-here
   GROQ_DEFAULT_MODEL=llama-3.3-70b-versatile
   PYTHONPATH=/app
   PORT=8005
   ```

8. Click **"Create Web Service"**

9. **Wait for deployment** (5-10 minutes)

10. **Copy the URL**: `https://chatengine-websocket.onrender.com`

### 2.2 Deploy API Gateway

1. Click **"New +"** → **"Web Service"**
2. Select same repository: `pnagilla/ChatEngine`
3. **Service Configuration**:
   ```
   Name: chatengine-api-gateway
   Region: Same as WebSocket (Oregon)
   Branch: main
   Root Directory: backend
   Runtime: Docker
   ```

4. **Build Settings**:
   ```
   Dockerfile Path: backend/Dockerfile
   Docker Context: backend
   Docker Command: uvicorn backend.services.api_gateway.main:app --host 0.0.0.0 --port 8000
   ```

5. **Environment Variables**:
   ```
   DATABASE_URL=postgresql+asyncpg://your-neon-connection-string
   REDIS_URL=redis://red-xxx.render.com:6379
   PYTHONPATH=/app
   PORT=8000
   ALLOWED_ORIGINS=https://your-frontend.vercel.app
   ```

6. Click **"Create Web Service"**

7. **Copy the URL**: `https://chatengine-api-gateway.onrender.com`

### 2.3 Deploy User Service

1. Click **"New +"** → **"Web Service"**
2. Select repository: `pnagilla/ChatEngine`
3. **Service Configuration**:
   ```
   Name: chatengine-user-service
   Region: Same as others (Oregon)
   Branch: main
   Root Directory: backend
   Runtime: Docker
   ```

4. **Build Settings**:
   ```
   Dockerfile Path: backend/Dockerfile
   Docker Context: backend
   Docker Command: uvicorn backend.services.user_service.main:app --host 0.0.0.0 --port 8001
   ```

5. **Environment Variables**:
   ```
   DATABASE_URL=postgresql+asyncpg://your-neon-connection-string
   REDIS_URL=redis://red-xxx.render.com:6379
   JWT_SECRET_KEY=your-super-secret-jwt-key-change-this
   JWT_ALGORITHM=HS256
   ACCESS_TOKEN_EXPIRE_MINUTES=1440
   PYTHONPATH=/app
   PORT=8001
   ```

6. Click **"Create Web Service"**

### 2.4 Deploy Conversation Service

1. Click **"New +"** → **"Web Service"**
2. Select repository: `pnagilla/ChatEngine`
3. **Service Configuration**:
   ```
   Name: chatengine-conversation-service
   Region: Same as others (Oregon)
   Branch: main
   Root Directory: backend
   Runtime: Docker
   ```

4. **Build Settings**:
   ```
   Dockerfile Path: backend/Dockerfile
   Docker Context: backend
   Docker Command: uvicorn backend.services.conversation_service.main:app --host 0.0.0.0 --port 8002
   ```

5. **Environment Variables**:
   ```
   DATABASE_URL=postgresql+asyncpg://your-neon-connection-string
   REDIS_URL=redis://red-xxx.render.com:6379
   PYTHONPATH=/app
   PORT=8002
   ```

6. Click **"Create Web Service"**

### 2.5 Create Redis Instance (Optional - Free tier might not include)

If Render doesn't offer free Redis, you can:
1. Use **Upstash Redis** (free): https://console.upstash.com/
2. Or temporarily comment out Redis dependency (not recommended for production)

---

## Step 3: Run Database Migrations

Once the services are deployed, you need to create the database tables.

### 3.1 Using Render Shell

1. Go to your **API Gateway** service in Render
2. Click on **"Shell"** tab (top right)
3. Run:
   ```bash
   cd backend
   alembic upgrade head
   ```

### 3.2 Verify Tables Created

In Neon dashboard:
1. Go to **"SQL Editor"**
2. Run:
   ```sql
   SELECT table_name FROM information_schema.tables
   WHERE table_schema = 'public';
   ```
3. You should see: `users`, `conversations`, `messages`

---

## Step 4: Deploy Frontend to Vercel

### 4.1 Connect GitHub to Vercel

1. Go to https://vercel.com/
2. Click **"Add New Project"**
3. Click **"Import Git Repository"**
4. Select `pnagilla/ChatEngine`
5. Click **"Import"**

### 4.2 Configure Project

1. **Framework Preset**: Vite
2. **Root Directory**: `frontend`
3. **Build Command**: `npm run build`
4. **Output Directory**: `dist`

### 4.3 Environment Variables

Click **"Environment Variables"** and add:

```
VITE_API_URL=https://chatengine-api-gateway.onrender.com
VITE_WS_URL=wss://chatengine-websocket.onrender.com
VITE_ENABLE_GUEST_MODE=true
```

### 4.4 Deploy

1. Click **"Deploy"**
2. Wait 2-3 minutes
3. You'll get a URL like: `https://chatengine-xxx.vercel.app`

---

## Step 5: Update CORS Settings

Now that you have your frontend URL, update backend CORS:

1. Go to **Render Dashboard**
2. For **API Gateway** service:
   - Go to "Environment" tab
   - Edit `ALLOWED_ORIGINS`:
     ```
     ALLOWED_ORIGINS=https://chatengine-xxx.vercel.app
     ```
   - Click "Save Changes"

3. Service will auto-redeploy (2-3 minutes)

---

## Step 6: Test Your Deployment

1. **Open your Vercel URL**: `https://chatengine-xxx.vercel.app`

2. **Test Guest Mode**:
   - Click "Continue as Guest"
   - Send a message: "Hello"
   - Should see AI response streaming

3. **Test Signup**:
   - Click "Sign Up"
   - Create account
   - Verify email works

4. **Test Login**:
   - Login with your account
   - Send messages
   - Check conversation history

---

## Troubleshooting

### Issue: Frontend shows "Cannot connect to server"

**Solution**:
1. Check if backend services are running on Render
2. Verify CORS settings include your Vercel URL
3. Check browser console for errors

### Issue: WebSocket connection fails

**Solution**:
1. Make sure WebSocket URL uses `wss://` not `ws://`
2. Check WebSocket service is running on Render
3. Verify `VITE_WS_URL` in Vercel environment variables

### Issue: Database connection error

**Solution**:
1. Verify Neon database is active
2. Check `DATABASE_URL` has `+asyncpg` in it
3. Make sure connection string has `?sslmode=require` at the end

### Issue: 401 Unauthorized from Groq API

**Solution**:
1. Check `GROQ_API_KEY` is set correctly in Render
2. Generate new key from https://console.groq.com/keys
3. Update all services with new key

---

## Cost Breakdown (Free Tier Limits)

| Service | Free Tier | Limit |
|---------|-----------|-------|
| **Neon** | ✅ Free | 3 projects, 0.5GB storage, 100 hours compute/month |
| **Render** | ✅ Free | 750 hours/month (sleeps after 15 min inactivity) |
| **Vercel** | ✅ Free | 100GB bandwidth, unlimited deployments |
| **Groq** | ✅ Free | 30 requests/minute, 14,400/day |

**Total Monthly Cost**: **$0** 🎉

### Free Tier Limitations:

**Render Free Tier**:
- ⚠️ Services sleep after 15 minutes of inactivity
- ⚠️ Cold start takes 30-60 seconds on first request
- ⚠️ Limited to 750 hours/month per account

**Neon Free Tier**:
- ⚠️ Database sleeps after 5 minutes of inactivity
- ⚠️ Auto-suspends compute after inactivity

**Workaround**: Use a cron job to ping your services every 10 minutes to keep them awake.

---

## Production Upgrades (Optional)

If you want better performance:

| Service | Upgrade | Cost |
|---------|---------|------|
| **Render** | Starter Plan | $7/month per service |
| **Neon** | Scale Plan | $19/month (always-on) |
| **Vercel** | Pro Plan | $20/month (more bandwidth) |

---

## Monitoring Your Deployment

### 1. Render Logs

```
Dashboard → Your Service → Logs
```
Real-time logs for debugging

### 2. Neon Metrics

```
Dashboard → Your Project → Monitoring
```
Database queries, connections, storage

### 3. Vercel Analytics

```
Dashboard → Your Project → Analytics
```
Page views, performance metrics

---

## Custom Domain (Optional)

### For Frontend (Vercel):
1. Go to Vercel project settings
2. Click "Domains"
3. Add your domain: `chatengine.yourdomain.com`
4. Follow DNS instructions

### For Backend (Render):
1. Go to service settings
2. Click "Custom Domains"
3. Add domain: `api.yourdomain.com`
4. Update DNS records

---

## Security Checklist

Before going live:

- [ ] All environment variables set correctly
- [ ] Groq API key is valid and has usage limits
- [ ] JWT secret is strong and unique
- [ ] CORS only allows your frontend domain
- [ ] Database has backups enabled (Neon)
- [ ] HTTPS is enforced (automatic on Vercel/Render)
- [ ] Rate limiting enabled (TODO: add this)
- [ ] Error logging set up (Sentry recommended)

---

## Maintenance

### Weekly:
- Check Groq API usage
- Monitor database size on Neon
- Review error logs

### Monthly:
- Update dependencies
- Check for security updates
- Review costs if on paid plans

---

## Support

If you encounter issues:
1. Check service logs (Render/Vercel dashboards)
2. Review this guide
3. Check GitHub issues: https://github.com/pnagilla/ChatEngine/issues

---

**Last Updated**: January 2026
**Version**: 1.0.0
