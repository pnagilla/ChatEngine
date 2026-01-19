# Complete Environment Variables for All Render Services

## CRITICAL: Copy these EXACTLY to each service

---

## Service 1: chatengine-websocket

```
PORT = 8005
PYTHONPATH = /app
USE_CLOUD_AI = true
CLOUD_AI_PROVIDER = groq
GROQ_API_KEY = [YOUR_GROQ_API_KEY]
GROQ_DEFAULT_MODEL = llama-3.3-70b-versatile
ENVIRONMENT = production
SECRET_KEY = [YOUR_SECRET_KEY]
JWT_SECRET_KEY = [YOUR_SECRET_KEY]
JWT_ALGORITHM = HS256
ALLOWED_ORIGINS = https://chat-engine-git-main-pranaya-reddys-projects.vercel.app
REDIS_URL = [YOUR_UPSTASH_REDIS_URL]
DATABASE_URL = postgresql+asyncpg://neondb_owner:npg_bHOuf1tzdC3A@ep-ancient-hall-ah37inov-pooler.us-east-1.aws.neon.tech/neondb
```

---

## Service 2: chatengine-api-gateway

```
PORT = 8000
PYTHONPATH = /app
ENVIRONMENT = production
SECRET_KEY = [YOUR_SECRET_KEY]
JWT_SECRET_KEY = [YOUR_SECRET_KEY]
JWT_ALGORITHM = HS256
ALLOWED_ORIGINS = https://chat-engine-git-main-pranaya-reddys-projects.vercel.app
DATABASE_URL = postgresql+asyncpg://neondb_owner:npg_bHOuf1tzdC3A@ep-ancient-hall-ah37inov-pooler.us-east-1.aws.neon.tech/neondb
```

---

## Service 3: chatengine-user-service

```
PORT = 8001
PYTHONPATH = /app
ENVIRONMENT = production
SECRET_KEY = [YOUR_SECRET_KEY]
JWT_SECRET_KEY = [YOUR_SECRET_KEY]
JWT_ALGORITHM = HS256
ALLOWED_ORIGINS = https://chat-engine-git-main-pranaya-reddys-projects.vercel.app
REDIS_URL = [YOUR_UPSTASH_REDIS_URL]
DATABASE_URL = postgresql+asyncpg://neondb_owner:npg_bHOuf1tzdC3A@ep-ancient-hall-ah37inov-pooler.us-east-1.aws.neon.tech/neondb
```

---

## Service 4: chatengine-conversation-service

```
PORT = 8002
PYTHONPATH = /app
ENVIRONMENT = production
SECRET_KEY = [YOUR_SECRET_KEY]
JWT_SECRET_KEY = [YOUR_SECRET_KEY]
JWT_ALGORITHM = HS256
ALLOWED_ORIGINS = https://chat-engine-git-main-pranaya-reddys-projects.vercel.app
REDIS_URL = [YOUR_UPSTASH_REDIS_URL]
DATABASE_URL = postgresql+asyncpg://neondb_owner:npg_bHOuf1tzdC3A@ep-ancient-hall-ah37inov-pooler.us-east-1.aws.neon.tech/neondb
```

---

## IMPORTANT NOTES:

### 1. DATABASE_URL Format:
- ❌ WRONG: `postgresql+asyncpg://...?sslmode=require`
- ❌ WRONG: `postgresql+asyncpg://...-c-3.aws...` (remove `-c-3`)
- ✅ CORRECT: `postgresql+asyncpg://neondb_owner:npg_bHOuf1tzdC3A@ep-ancient-hall-ah37inov-pooler.us-east-1.aws.neon.tech/neondb`

**NO query parameters at the end!** asyncpg connects with SSL by default to Neon.

### 2. REDIS_URL:
You need to replace `[YOUR_UPSTASH_REDIS_URL]` with the actual URL from Upstash.

**To get it:**
1. Go to Upstash console
2. Click your database
3. Click "REST API" or "Details" tab
4. Find the connection string that looks like:
   `redis://default:AbCdEfGh1234567890@great-satyr-37497.upstash.io:6379`
5. Copy the ENTIRE string (with the real password, not `********`)

### 3. ALLOWED_ORIGINS:
- ❌ WRONG: `["https://..."]` (with brackets)
- ✅ CORRECT: `https://chat-engine-git-main-pranaya-reddys-projects.vercel.app` (plain URL)

---

## Step-by-Step Instructions:

### For chatengine-user-service:
1. Go to Render → chatengine-user-service → Environment
2. **DELETE** the `BACKEND_CORS_ORIGINS` variable if it exists
3. **DELETE** the `ACCESS_TOKEN_EXPIRE_MINUTES` variable if it exists
4. Make sure you have EXACTLY these 9 variables:
   - PORT
   - PYTHONPATH
   - ENVIRONMENT
   - SECRET_KEY
   - JWT_SECRET_KEY
   - JWT_ALGORITHM
   - ALLOWED_ORIGINS
   - REDIS_URL
   - DATABASE_URL
5. Save changes
6. Click "Manual Deploy" → "Deploy latest commit"

### For chatengine-conversation-service:
Repeat the exact same steps as user-service, but use PORT=8002

---

## Verification Checklist:

After adding all environment variables to both services:

- [ ] DATABASE_URL has NO `?sslmode=require` at the end
- [ ] DATABASE_URL has NO `-c-3` in the hostname
- [ ] DATABASE_URL starts with `postgresql+asyncpg://`
- [ ] REDIS_URL starts with `redis://default:`
- [ ] REDIS_URL has the actual password (not `********`)
- [ ] ALLOWED_ORIGINS is plain URL (no brackets)
- [ ] Both services have ENVIRONMENT=production
- [ ] Both services have SECRET_KEY (64 characters)
- [ ] Both services have JWT_SECRET_KEY (same as SECRET_KEY)
- [ ] Both services have JWT_ALGORITHM=HS256

---

## Common Errors and Fixes:

### Error: "TypeError: connect() got an unexpected keyword argument 'sslmode'"
**Fix:** Remove `?sslmode=require` from DATABASE_URL

### Error: "Application startup failed. Exiting."
**Causes:**
1. Missing REDIS_URL
2. Missing SECRET_KEY
3. Missing JWT_SECRET_KEY
4. Wrong DATABASE_URL format

### Error: "Cannot parse CORS origins"
**Fix:** Change ALLOWED_ORIGINS from `["url"]` to just `url`

---

**Last Updated:** January 17, 2026
