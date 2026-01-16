# Production Security Checklist

Complete checklist before deploying ChatEngine to production.

---

## 🔒 Critical Security Settings

### 1. Environment Variables (Render/Vercel)

**For ALL Backend Services (Render):**

```bash
# Database
DATABASE_URL=postgresql+asyncpg://user:pass@ep-xxx.neon.tech/verceldb?sslmode=require

# JWT Secret (IMPORTANT: Use the generated one!)
SECRET_KEY=2362b002e7173c0499b0292090627358d594f8f222869a41a73ff8d3231c5008
JWT_SECRET_KEY=2362b002e7173c0499b0292090627358d594f8f222869a41a73ff8d3231c5008
JWT_ALGORITHM=HS256

# CORS (Replace with YOUR Vercel URL)
ALLOWED_ORIGINS=https://your-app.vercel.app
BACKEND_CORS_ORIGINS=https://your-app.vercel.app

# Environment
ENVIRONMENT=production

# Groq API
USE_CLOUD_AI=true
CLOUD_AI_PROVIDER=groq
GROQ_API_KEY=gsk_YOUR_NEW_KEY_HERE
```

**For Frontend (Vercel):**

```bash
VITE_API_URL=https://chatengine-api-gateway.onrender.com
VITE_WS_URL=wss://chatengine-websocket.onrender.com
```

---

## ✅ Security Checklist

### Before Deployment:

- [ ] **Generate new JWT secret**
  ```bash
  openssl rand -hex 32
  ```
  Copy output and use as `SECRET_KEY` and `JWT_SECRET_KEY`

- [ ] **Verify Groq API key is NEW (not revoked)**
  - Old key starts with: `gsk_GWUWs8qrY1eEHqO3...` ❌
  - Get new key from: https://console.groq.com/keys ✅

- [ ] **Update CORS to whitelist YOUR domain only**
  ```bash
  # Good:
  ALLOWED_ORIGINS=https://chatengine-abc123.vercel.app

  # Bad:
  ALLOWED_ORIGINS=*  ❌
  ```

- [ ] **Set ENVIRONMENT=production**
  This enables production security checks

- [ ] **Database URL has SSL enabled**
  ```bash
  # Must end with:
  ?sslmode=require
  ```

- [ ] **No `.env` file in Git**
  ```bash
  git check-ignore .env  # Should output: .env
  ```

- [ ] **All secrets in environment variables, not code**
  - Search code for hardcoded keys:
  ```bash
  git grep -i "gsk_" | grep -v ".md\|.example"  # Should be empty
  ```

---

## 🎯 Security Features Enabled

### ✅ Already Implemented:

1. **IP-Based Rate Limiting**: 60 requests/minute per IP
2. **User-Level Rate Limiting**: Protects Groq API quota
   - Authenticated users: 10 messages/minute, 100/day
   - Guest users: 5 messages/minute, 100/day
   - Prevents individual users from exhausting API quota
3. **Security Headers**: XSS, clickjacking, MIME sniffing protection
4. **CORS Whitelist**: Only your domain allowed
5. **Password Hashing**: bcrypt with salt
6. **JWT Tokens**: Secure token-based auth
7. **Input Validation**: Pydantic validators
8. **SQL Injection Protection**: SQLAlchemy ORM
9. **Error Handling**: No info leakage
10. **HTTPS**: Automatic on Vercel/Render
11. **Secure Logging**: No secrets in logs

---

## 🔍 Testing Security

### After Deployment:

**1. Test Rate Limiting:**
```bash
# Send 65 requests rapidly
for i in {1..65}; do
  curl https://your-api.onrender.com/api/v1/health
  sleep 0.5
done

# Should get 429 (Too Many Requests) after 60th request
```

**2. Test CORS:**
```bash
# Should be rejected (wrong origin)
curl -X GET https://your-api.onrender.com/api/v1/health \
  -H "Origin: https://evil-site.com" \
  -v

# Should see: "Access-Control-Allow-Origin" NOT present
```

**3. Test Security Headers:**
```bash
curl -I https://your-app.vercel.app

# Should see these headers:
# X-Frame-Options: DENY
# X-Content-Type-Options: nosniff
# X-XSS-Protection: 1; mode=block
# Strict-Transport-Security: max-age=31536000
```

**4. Test HTTPS Enforcement:**
```bash
# HTTP should redirect to HTTPS
curl -I http://your-app.vercel.app

# Should see: 301 or 308 redirect to https://
```

**5. Test Password Validation:**
- Try weak password: "password" - Should be rejected
- Try short password: "abc" - Should be rejected
- Try no uppercase: "password123" - Should be rejected

**6. Test SQL Injection:**
```bash
# Try malicious input
curl -X POST https://your-api.onrender.com/api/v1/auth/login \
  -H "Content-Type: application/json" \
  -d '{"email":"admin@test.com OR 1=1--","password":"test"}'

# Should get 422 (Validation Error) or 401 (Invalid credentials)
# NOT 500 (Internal Server Error)
```

---

## 🛡️ Groq API Protection (User-Level Rate Limiting)

### Why This Matters:

**Groq API is FREE but has limits:**
- 30 requests/minute per API key
- 14,400 requests/day per API key

**ChatEngine's multi-model system uses:**
- 6 model queries per user message
- 6 self-scoring queries per user message
- **Total: 12 API calls per message**

**Without user limits:**
- 30 requests ÷ 12 = Only 2.5 messages/minute for ALL users combined!
- A single user could exhaust your entire quota

**With user-level limits:**
- Authenticated users: 10 messages/minute = 120 Groq calls/min (if all users hit max)
- Guest users: 5 messages/minute = 60 Groq calls/min
- Daily limit: 100 messages/user/day = 1,200 Groq calls/user/day

### How It Works:

1. **Tracks each user separately** (by user_id for authenticated, connection_id for guests)
2. **Checks limits before processing** any chat message
3. **Returns helpful error** with exact wait time
4. **Resets automatically** (minute counter resets every 60 seconds)

### User Experience:

When limit exceeded, user sees:
```
"Rate limit exceeded. Please wait 45 seconds."
```

Or for daily limit:
```
"Daily limit reached. Resets in 8 hours."
```

### Adjusting Limits:

Edit `backend/shared/middleware/user_rate_limit.py`:
```python
user_rate_limiter = UserRateLimiter(
    messages_per_minute_authenticated=10,  # Change this
    messages_per_minute_guest=5,           # Change this
    messages_per_day=100                   # Change this
)
```

---

## 🚨 What to Monitor

### Set Up Alerts For:

1. **Failed Login Attempts**
   - >10 failed logins from same IP in 5 minutes

2. **IP Rate Limit Violations**
   - Track IPs hitting the 60 req/min limit

3. **User Rate Limit Violations**
   - Track users hitting message limits
   - May indicate bots or abuse

4. **500 Errors**
   - Any internal server errors

5. **Groq API Usage**
   - Monitor daily request count
   - Set alert at 80% of quota (11,520 requests/day)
   - Track API errors (401 = key issue, 429 = quota exceeded)

6. **Database Connections**
   - Alert if connection pool maxed out

---

## 📊 Security Monitoring Tools

### Recommended (Optional):

1. **Sentry** (Error Tracking)
   - Free tier: 5,000 events/month
   - https://sentry.io/

2. **Uptime Robot** (Uptime Monitoring)
   - Free tier: 50 monitors
   - https://uptimerobot.com/

3. **Render Logs** (Built-in)
   - View in Render dashboard
   - Set up log retention

---

## 🔄 Ongoing Security Maintenance

### Monthly:

- [ ] Rotate Groq API key
  1. Create new key
  2. Update in Render env vars
  3. Test
  4. Revoke old key

- [ ] Review access logs
  - Check for suspicious activity
  - Review rate limit violations

- [ ] Update dependencies
  ```bash
  pip list --outdated
  npm outdated
  ```

### Quarterly:

- [ ] Security audit
  - Review OWASP Top 10
  - Check for new vulnerabilities

- [ ] Rotate JWT secret (if using refresh tokens)

- [ ] Review and update CORS origins

---

## 🆘 Incident Response Plan

### If API Key Leaked:

1. **Immediately revoke** the key at https://console.groq.com/keys
2. Generate new key
3. Update all services with new key
4. Check API usage for abnormal activity
5. Review how leak occurred and prevent future

### If Database Breach Suspected:

1. Check Neon logs for unauthorized access
2. Rotate database password
3. Review user account activity
4. Notify affected users if needed
5. Update connection strings in all services

### If DDoS Attack:

1. Check rate limiting is working
2. Review Render/Vercel DDoS protection
3. Consider upgrading to paid tier for better protection
4. Block malicious IPs if possible

---

## ✅ Final Pre-Launch Checklist

The day before going live:

- [ ] All environment variables set correctly
- [ ] JWT secret is strong and unique (64 chars)
- [ ] CORS only allows your domain
- [ ] Rate limiting tested and working
- [ ] Security headers present in responses
- [ ] Error messages don't leak info
- [ ] HTTPS enforced everywhere
- [ ] Database backups enabled (Neon)
- [ ] Monitoring/alerting configured
- [ ] Incident response plan documented
- [ ] Team knows how to respond to security incidents

---

## 📞 Security Resources

- **OWASP Top 10**: https://owasp.org/www-project-top-ten/
- **Neon Security**: https://neon.tech/docs/security
- **Render Security**: https://render.com/docs/security
- **Vercel Security**: https://vercel.com/security

---

**Generated JWT Secret (Use This!):**
```
2362b002e7173c0499b0292090627358d594f8f222869a41a73ff8d3231c5008
```

**Copy this to Render environment variables:**
- `SECRET_KEY`
- `JWT_SECRET_KEY`

---

**Last Updated**: January 2026
**Status**: Ready for Production ✅
