# ChatEngine Deployment Guide

Step-by-step guide to deploy ChatEngine to production.

---

## Prerequisites

✅ Accounts created:
- Render (backend hosting)
- Vercel (frontend hosting)
- Neon (PostgreSQL database)
- Groq API key ready

---

## Phase 1: Deploy Database (Neon) ⏱️ 10 minutes

### Step 1.1: Create Neon Project via Vercel

Since Neon requires Vercel integration:

1. **Go to Vercel Dashboard**
   - https://vercel.com/dashboard

2. **Create New Project** (we'll use it for frontend later)
   - Click "Add New..." → "Project"
   - Skip Git import for now (we'll do this in Phase 2)
   - Just create an empty project named `chatengine`

3. **Add Neon Integration**
   - In your Vercel project, go to "Storage" tab
   - Click "Create Database"
   - Select "Neon (Serverless Postgres)"
   - Click "Continue"
   - Choose region (select closest to your users)
   - Click "Create"

4. **Get Database Connection String**
   - After creation, Vercel will show environment variables
   - Copy the `DATABASE_URL` (starts with `postgresql://`)
   - It will look like: `postgresql://user:pass@ep-xxx-xxx.us-east-2.aws.neon.tech/verceldb?sslmode=require`
   - **Save this - you'll need it for Render!**

---

## Phase 2: Deploy Frontend (Vercel) ⏱️ 15 minutes

### Step 2.1: Push Code to GitHub (if not already)

```bash
cd /Users/prashanth/Desktop/ChatEngine

# Check if remote exists
git remote -v

# If no remote, add it (replace with YOUR GitHub repo URL)
git remote add origin https://github.com/YOUR_USERNAME/ChatEngine.git

# Push to GitHub
git push -u origin main
```

### Step 2.2: Deploy to Vercel

1. **Connect GitHub Repository**
   - Go to https://vercel.com/new
   - Click "Import Git Repository"
   - Select your `ChatEngine` repository
   - Click "Import"

2. **Configure Build Settings**
   - Framework Preset: `Vite`
   - Root Directory: `frontend`
   - Build Command: `npm run build`
   - Output Directory: `dist`
   - Install Command: `npm install`

3. **Add Environment Variables**

   Click "Environment Variables" and add:

   ```
   VITE_API_URL=https://chatengine-api-gateway.onrender.com
   VITE_WS_URL=wss://chatengine-websocket.onrender.com
   ```

   **Note:** We'll update these URLs after deploying backend in Phase 3

4. **Deploy**
   - Click "Deploy"
   - Wait 2-3 minutes
   - You'll get a URL like: `https://chatengine-abc123.vercel.app`
   - **Save this URL!**

---

## Phase 3: Deploy Backend (Render) ⏱️ 25 minutes

### Step 3.1: Prepare Environment Variables

Open the deployment guide and copy these values:

```bash
# Database (from Neon/Vercel)
DATABASE_URL=postgresql+asyncpg://user:pass@ep-xxx.neon.tech/verceldb?sslmode=require

# JWT Secret (from PRODUCTION_SECURITY_CHECKLIST.md)
SECRET_KEY=2362b002e7173c0499b0292090627358d594f8f222869a41a73ff8d3231c5008
JWT_SECRET_KEY=2362b002e7173c0499b0292090627358d594f8f222869a41a73ff8d3231c5008
JWT_ALGORITHM=HS256

# CORS (use your Vercel URL from Step 2.2)
ALLOWED_ORIGINS=https://chatengine-abc123.vercel.app
BACKEND_CORS_ORIGINS=https://chatengine-abc123.vercel.app

# Environment
ENVIRONMENT=production

# Groq API
USE_CLOUD_AI=true
CLOUD_AI_PROVIDER=groq
GROQ_API_KEY=gsk_YOUR_API_KEY_HERE
```

### Step 3.2: Deploy Using Render Blueprint

1. **Go to Render Dashboard**
   - https://dashboard.render.com/

2. **Create New Blueprint**
   - Click "New +" → "Blueprint"
   - Connect your GitHub account
   - Select `ChatEngine` repository
   - Render will detect `render.yaml`

3. **Configure Services**

   Render will show 4 services to create:
   - ✅ `chatengine-websocket`
   - ✅ `chatengine-api-gateway`
   - ✅ `chatengine-user-service`
   - ✅ `chatengine-conversation-service`

4. **Add Environment Variables to ALL Services**

   For EACH service, click "Advanced" and add the environment variables from Step 3.1

   **IMPORTANT:**
   - Add the SAME environment variables to ALL 4 services
   - Make sure `GROQ_API_KEY` is your actual key (starts with `gsk_`)
   - Make sure `ALLOWED_ORIGINS` is your Vercel URL

5. **Deploy**
   - Click "Apply"
   - Render will build and deploy all 4 services
   - This takes 10-15 minutes
   - Each service will get a URL like:
     - `https://chatengine-websocket-xxx.onrender.com`
     - `https://chatengine-api-gateway-xxx.onrender.com`
     - etc.

6. **Save Backend URLs**

   After deployment, note these URLs:
   - API Gateway URL: `https://chatengine-api-gateway-xxx.onrender.com`
   - WebSocket URL: `https://chatengine-websocket-xxx.onrender.com`

---

## Phase 4: Run Database Migrations ⏱️ 5 minutes

After backend services are deployed, we need to create database tables.

### Option A: Using Render Shell

1. **Open Shell in API Gateway Service**
   - Go to Render Dashboard → `chatengine-api-gateway`
   - Click "Shell" tab
   - Run:
   ```bash
   cd backend
   alembic upgrade head
   ```

### Option B: Using Local Terminal

1. **Update local .env with production DATABASE_URL**
   ```bash
   # Temporarily update .env
   DATABASE_URL=postgresql+asyncpg://user:pass@ep-xxx.neon.tech/verceldb?sslmode=require
   ```

2. **Run migrations locally**
   ```bash
   cd backend
   alembic upgrade head
   ```

3. **Revert .env to local database**
   ```bash
   DATABASE_URL=postgresql+asyncpg://chatengine:chatengine@localhost:5432/chatengine
   ```

---

## Phase 5: Update Frontend URLs ⏱️ 2 minutes

Now that backend is deployed, update frontend environment variables with correct URLs.

1. **Go to Vercel Dashboard**
   - Select your `chatengine` project
   - Go to "Settings" → "Environment Variables"

2. **Update These Variables**
   ```
   VITE_API_URL=https://chatengine-api-gateway-XXX.onrender.com
   VITE_WS_URL=wss://chatengine-websocket-XXX.onrender.com
   ```

   Replace `XXX` with your actual Render service URLs

3. **Redeploy Frontend**
   - Go to "Deployments" tab
   - Click "..." on latest deployment → "Redeploy"
   - Wait 2 minutes

---

## Phase 6: Update Backend CORS ⏱️ 2 minutes

Update backend to allow requests from your Vercel frontend.

1. **Go to Render Dashboard**
   - Open EACH of the 4 backend services

2. **Update Environment Variables**

   For each service, update:
   ```
   ALLOWED_ORIGINS=https://your-actual-vercel-url.vercel.app
   BACKEND_CORS_ORIGINS=https://your-actual-vercel-url.vercel.app
   ```

3. **Services Will Auto-Redeploy**
   - Render detects env var changes and redeploys
   - Wait 5 minutes for all services to restart

---

## Phase 7: Integration with Your Personal Website

### Option A: Embed as iFrame

Add this to your personal website:

```html
<iframe
  src="https://your-chatengine.vercel.app"
  width="100%"
  height="600px"
  style="border: 1px solid #ccc; border-radius: 8px;"
></iframe>
```

### Option B: Add as Link

```html
<a href="https://your-chatengine.vercel.app" target="_blank">
  Try My AI Chat Engine
</a>
```

### Option C: Custom Domain

1. **Add Custom Domain in Vercel**
   - Go to Project Settings → Domains
   - Add: `chat.yourwebsite.com`
   - Follow Vercel's DNS instructions

2. **Update CORS in Render**
   ```
   ALLOWED_ORIGINS=https://chat.yourwebsite.com
   BACKEND_CORS_ORIGINS=https://chat.yourwebsite.com
   ```

---

## Phase 8: Testing ⏱️ 10 minutes

### Test 1: Frontend Loads

1. Visit your Vercel URL
2. Should see ChatEngine login page
3. No console errors (press F12 → Console)

### Test 2: User Registration

1. Click "Register"
2. Create test account
3. Should redirect to chat page

### Test 3: Chat Functionality

1. Send a message
2. Should see "Thinking..." animation
3. Should receive AI response
4. Check browser console for errors

### Test 4: Guest Mode

1. Open in incognito window
2. Click "Continue as Guest"
3. Send a message
4. Should work without login

### Test 5: Rate Limiting

1. Send 11 messages quickly
2. 11th message should show rate limit error
3. Wait 60 seconds, try again - should work

---

## Troubleshooting

### Error: "Failed to connect to WebSocket"

**Cause:** Frontend can't reach backend WebSocket service

**Fix:**
1. Check Render logs: `chatengine-websocket` → Logs
2. Verify service is running (green status)
3. Check `VITE_WS_URL` in Vercel env vars
4. Make sure it starts with `wss://` (not `ws://`)

### Error: "CORS policy blocked"

**Cause:** Backend CORS doesn't allow frontend domain

**Fix:**
1. Check `ALLOWED_ORIGINS` in ALL 4 Render services
2. Must exactly match Vercel URL (no trailing slash)
3. Update and wait for services to redeploy

### Error: "Database connection failed"

**Cause:** Wrong DATABASE_URL or migrations not run

**Fix:**
1. Check Neon database is running
2. Verify `DATABASE_URL` in Render env vars
3. Run migrations (Phase 4)
4. Check Render logs for specific error

### Error: "Groq API 401 Unauthorized"

**Cause:** Invalid or missing API key

**Fix:**
1. Get NEW key from https://console.groq.com/keys
2. Update `GROQ_API_KEY` in ALL 4 Render services
3. Services will auto-redeploy

---

## Security Checklist (Before Going Live)

Review: `PRODUCTION_SECURITY_CHECKLIST.md`

- [ ] JWT secret is the strong generated one (64 chars)
- [ ] CORS only allows YOUR Vercel domain
- [ ] ENVIRONMENT=production in all services
- [ ] Database URL has `?sslmode=require`
- [ ] No secrets in Git (check: `git log --all -S "gsk_"`)
- [ ] Groq API key is valid and not revoked
- [ ] All services show "Live" status in Render
- [ ] Frontend deployed successfully in Vercel

---

## Post-Deployment Monitoring

### Daily Checks:

1. **Groq API Usage**
   - https://console.groq.com/usage
   - Should stay under 14,400 requests/day

2. **Render Service Health**
   - https://dashboard.render.com/
   - All services should show green "Live"

3. **Error Logs**
   - Check Render logs for 500 errors
   - Check Vercel logs for frontend errors

### Weekly Checks:

1. **Database Backup** (Neon does this automatically)
2. **Review failed login attempts**
3. **Check for rate limit violations**

---

## Costs (Free Tier Limits)

**Render Free Tier:**
- 750 hours/month per service
- 4 services × 750 = 3,000 hours (but limited to 750 total)
- **Note:** Free services sleep after 15 min inactivity
- First request after sleep takes 30-60 seconds

**Vercel Free Tier:**
- 100 GB bandwidth/month
- Unlimited deployments
- Custom domains supported

**Neon Free Tier:**
- 512 MB storage
- 0.5 GB RAM
- Auto-suspend after 5 min inactivity

**Groq Free Tier:**
- 30 requests/min
- 14,400 requests/day
- Completely free (no credit card needed)

**Total Cost: $0/month** ✅

---

## Upgrading Services (If Needed)

### Render Paid ($7/month per service)
- No sleep time
- Always-on
- Better performance

### Vercel Pro ($20/month)
- More bandwidth
- Better analytics
- Team features

### Neon Paid ($19/month)
- More storage
- Always-on (no auto-suspend)
- Point-in-time recovery

---

## Your Personal Website Integration

**Tell me about your personal website:**

1. What platform is it on? (WordPress, React, HTML, etc.)
2. Do you have a domain name? (e.g., `yourname.com`)
3. Where do you want ChatEngine to appear?
   - Embedded in a page?
   - As a separate link?
   - As a subdomain (chat.yourname.com)?

I can provide specific integration code based on your setup!

---

## Summary

**Deployment Order:**
1. ✅ Neon Database (via Vercel integration)
2. ✅ Vercel Frontend (placeholder URLs)
3. ✅ Render Backend (4 services with env vars)
4. ✅ Run Database Migrations
5. ✅ Update Frontend URLs
6. ✅ Update Backend CORS
7. ✅ Test Everything
8. ✅ Integrate with Personal Website

**Estimated Total Time:** 60-90 minutes

**Difficulty:** Medium (mostly copy-paste configuration)

---

**Ready to start?** Let me know:
1. Your personal website details (for integration)
2. If you want me to walk through each phase step-by-step
3. Any specific questions before we begin

---

**Last Updated:** January 2026
**Status:** Ready for Deployment ✅
