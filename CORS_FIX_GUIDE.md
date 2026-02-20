# CORS Fix Guide - chat.nagilla.me Login Issue

## Problem Identified

Your custom domain **chat.nagilla.me** is working, but login/registration is failing because the backend services don't have chat.nagilla.me in their ALLOWED_ORIGINS configuration.

**Symptom**: Guest mode works (no backend calls), but login/register fails (requires backend API calls)

---

## Solution: Update CORS in All 4 Render Services

You need to add `https://chat.nagilla.me` to the `ALLOWED_ORIGINS` environment variable in all 4 backend services.

### Services to Update:

1. **API Gateway**: https://dashboard.render.com/web/srv-ctg8f12j1k6c73csqh90
2. **WebSocket Service**: https://dashboard.render.com/web/srv-ctg8f0t6l47c73cspd3g
3. **User Service**: https://dashboard.render.com/web/srv-ctg8f0d6l47c73cspd1g
4. **Conversation Service**: https://dashboard.render.com/web/srv-ctg8f1aj1k6c73csqh8g

---

## Step-by-Step Instructions

### For Each Service:

1. Click the service link above
2. Click **Environment** in the left sidebar
3. Find the `ALLOWED_ORIGINS` variable
4. Click **Edit** (pencil icon)
5. **Update the value to include chat.nagilla.me:**

**New value** (copy this exactly):
```
https://chat-engine-git-main-pranaya-reddys-projects.vercel.app,https://chat.nagilla.me,https://nagilla.me,https://www.nagilla.me
```

6. Click **Save Changes**
7. Wait for the service to redeploy (takes ~1-2 minutes)

### Important Notes:
- ✅ Use commas (`,`) to separate origins, NO spaces
- ✅ Include `https://` prefix for each domain
- ✅ Keep the existing Vercel URL in the list
- ✅ Add both `chat.nagilla.me` and `nagilla.me` for flexibility
- ✅ Update ALL 4 services (not just one!)

---

## Verification Checklist

After updating all 4 services:

### 1. Wait for All Services to Redeploy
Check that all 4 services show "Live" status:
```bash
curl https://chatengine-api-gateway.onrender.com/api/v1/health
curl https://chatengine-websocket.onrender.com/health
curl https://chatengine-user-service.onrender.com/health
curl https://chatengine-conversation-service.onrender.com/health
```

All should return `{"status":"healthy"}` or similar.

### 2. Test CORS Configuration
```bash
# Test API Gateway CORS
curl -X OPTIONS https://chatengine-api-gateway.onrender.com/api/v1/auth/login \
  -H "Origin: https://chat.nagilla.me" \
  -H "Access-Control-Request-Method: POST" \
  -v 2>&1 | grep "access-control-allow-origin"
```

**Expected output:**
```
< access-control-allow-origin: https://chat.nagilla.me
```

### 3. Test Login Flow
1. Open https://chat.nagilla.me
2. Click "Register here"
3. Fill in the form:
   - Full Name: Test User
   - Email: test@example.com
   - Password: test1234
   - Confirm Password: test1234
4. Click "Create Account"
5. **Should redirect to login page** with success message
6. Login with the credentials
7. **Should successfully log in** and show chat interface

### 4. Check Browser Console (F12)
- Open browser DevTools (press F12)
- Go to **Console** tab
- Try to register/login
- **Should NOT see any CORS errors** like:
  ❌ "Access to XMLHttpRequest at ... has been blocked by CORS policy"
  ❌ "No 'Access-Control-Allow-Origin' header is present"

If you see these errors, CORS is not configured correctly.

---

## Troubleshooting

### Issue 1: Still Getting CORS Errors After Update

**Solution:**
1. Verify you updated ALL 4 services (not just API Gateway)
2. Check that all 4 services finished redeploying
3. Clear browser cache or test in incognito mode
4. Wait 2-3 minutes for changes to fully propagate

### Issue 2: Services Won't Redeploy

**Solution:**
1. Check Render dashboard for deployment errors
2. Try manually triggering redeploy: Service → Manual Deploy → Deploy Latest Commit
3. Check service logs for errors

### Issue 3: Login Still Fails (No CORS Error)

**Possible causes:**
1. Backend services are sleeping (ping them using wake-services.sh)
2. Database connection issue (check Render logs)
3. Invalid credentials (check error message)
4. Wrong API URL in frontend (check VITE_API_BASE_URL in Vercel)

**Check logs:**
```bash
# View logs for each service in Render dashboard
# Look for errors related to authentication
```

### Issue 4: Works on Vercel URL but Not chat.nagilla.me

**Cause:** CORS not updated correctly

**Solution:**
1. Double-check you added `https://chat.nagilla.me` to ALLOWED_ORIGINS
2. Ensure no typos (exact URL with https://)
3. No trailing slashes
4. Verify with CORS test command above

---

## Expected ALLOWED_ORIGINS Configuration

After the fix, each service should have this exact value:

```
ALLOWED_ORIGINS=https://chat-engine-git-main-pranaya-reddys-projects.vercel.app,https://chat.nagilla.me,https://nagilla.me,https://www.nagilla.me
```

**Breakdown:**
- `https://chat-engine-git-main-pranaya-reddys-projects.vercel.app` - Original Vercel URL
- `https://chat.nagilla.me` - Your custom subdomain (MAIN FIX)
- `https://nagilla.me` - Your portfolio domain (for API calls from portfolio if needed)
- `https://www.nagilla.me` - www subdomain (optional, for future)

---

## Quick Test Script

Run this after updating to verify everything works:

```bash
#!/bin/bash

echo "Testing CORS configuration for chat.nagilla.me..."
echo ""

echo "1. Testing API Gateway CORS..."
RESULT=$(curl -s -X OPTIONS https://chatengine-api-gateway.onrender.com/api/v1/auth/login \
  -H "Origin: https://chat.nagilla.me" \
  -H "Access-Control-Request-Method: POST" \
  -I 2>&1 | grep -i "access-control-allow-origin")

if [[ "$RESULT" == *"chat.nagilla.me"* ]]; then
  echo "✅ API Gateway CORS: OK"
else
  echo "❌ API Gateway CORS: FAILED"
  echo "   Expected: access-control-allow-origin: https://chat.nagilla.me"
  echo "   Got: $RESULT"
fi

echo ""
echo "2. Testing User Service health..."
HEALTH=$(curl -s https://chatengine-user-service.onrender.com/health)
if [[ "$HEALTH" == *"healthy"* ]] || [[ "$HEALTH" == *"ok"* ]]; then
  echo "✅ User Service: OK"
else
  echo "❌ User Service: Not responding"
fi

echo ""
echo "3. Testing WebSocket service..."
WS_HEALTH=$(curl -s https://chatengine-websocket.onrender.com/health)
if [[ "$WS_HEALTH" == *"healthy"* ]] || [[ "$WS_HEALTH" == *"ok"* ]]; then
  echo "✅ WebSocket Service: OK"
else
  echo "❌ WebSocket Service: Not responding"
fi

echo ""
echo "Done! If all checks passed, try logging in at https://chat.nagilla.me"
```

Save as `test-cors.sh` and run:
```bash
chmod +x test-cors.sh
./test-cors.sh
```

---

## After the Fix Works

Once login/registration is working:

1. **Test thoroughly:**
   - Register new account
   - Login
   - Send messages
   - Create conversations
   - Logout and login again

2. **Update your portfolio:**
   - Verify link at nagilla.me works
   - Test opening in new tab
   - Confirm no errors

3. **Monitor UptimeRobot:**
   - Ensure services stay awake
   - Check response times

---

## Summary

**What you need to do:**
1. Update ALLOWED_ORIGINS in ALL 4 Render services
2. Add: `https://chat.nagilla.me` to the comma-separated list
3. Wait for all services to redeploy (~2 minutes each)
4. Test login at https://chat.nagilla.me
5. Should work! ✅

**The fix:** Your backend doesn't know chat.nagilla.me is allowed to make API calls. Adding it to ALLOWED_ORIGINS tells the backend to accept requests from your custom domain.

Let me know once you've updated the services and I'll help verify everything is working!
