# How to Check Render Logs for CORS Configuration

## Problem
CORS is not working - even for the original Vercel URL and localhost. This means the `ALLOWED_ORIGINS` environment variable is not being read correctly by the services.

---

## Step 1: Check API Gateway Logs

1. Go to: https://dashboard.render.com/web/srv-ctg8f12j1k6c73csqh90
2. Click **Logs** in the left sidebar
3. **Look for this line:**
   ```
   Using ALLOWED_ORIGINS from environment: https://...
   ```

### What You Should See:
```
Using ALLOWED_ORIGINS from environment: https://chat-engine-git-main-pranaya-reddys-projects.vercel.app,https://chat.nagilla.me,https://nagilla.me,https://www.nagilla.me
```

### If You Don't See This Line:
- The environment variable is NOT set correctly
- Or the service hasn't restarted since you changed it

---

## Step 2: Check Environment Variable Format

1. In the same service page, click **Environment** in left sidebar
2. Find `ALLOWED_ORIGINS`
3. **Verify the value is EXACTLY:**

```
https://chat-engine-git-main-pranaya-reddys-projects.vercel.app,https://chat.nagilla.me,https://nagilla.me,https://www.nagilla.me
```

### Common Mistakes to Avoid:
❌ Spaces after commas: `https://..., https://...`
✅ No spaces: `https://...,https://...`

❌ Missing https://: `chat.nagilla.me`
✅ With https://: `https://chat.nagilla.me`

❌ Trailing comma: `https://...,https://...,`
✅ No trailing comma: `https://...,https://...`

❌ Line breaks or newlines
✅ Single line

---

## Step 3: Manual Redeploy

If the environment variable looks correct but logs don't show it:

1. Click **Manual Deploy** button (top right)
2. Select **Deploy latest commit**
3. Click **Deploy**
4. Wait 2-3 minutes for deployment to complete
5. Check logs again for the "Using ALLOWED_ORIGINS" line

---

## Step 4: Alternative - Check Current CORS in Code

If you're still stuck, let's verify what the code is actually using:

### Option A: Add Debugging to Logs

We can temporarily add a print statement to see what CORS origins are being used.

### Option B: Test with Curl

Run this command to see what the service responds with:

```bash
curl -X OPTIONS https://chatengine-api-gateway.onrender.com/api/v1/auth/login \
  -H "Origin: https://chat-engine-git-main-pranaya-reddys-projects.vercel.app" \
  -H "Access-Control-Request-Method: POST" \
  -v 2>&1 | grep -i "access-control-allow-origin"
```

**If this shows nothing**, the ALLOWED_ORIGINS is definitely not configured.

---

## Step 5: Screenshot and Share

If none of the above works, take screenshots of:

1. **Environment Variables page** showing ALLOWED_ORIGINS value
2. **Logs page** showing startup logs (scroll to top after deployment)
3. **Events page** showing recent deployments

This will help me identify exactly what's wrong.

---

## Quick Fix Option

If you're stuck and need a quick fix, try this:

### Delete and Re-add ALLOWED_ORIGINS

1. Go to service → Environment
2. **Delete** the ALLOWED_ORIGINS variable (trash icon)
3. Click **Save Changes**
4. Wait for redeploy to finish
5. Click **Add Environment Variable**
6. Key: `ALLOWED_ORIGINS`
7. Value (copy-paste exactly):
   ```
   https://chat-engine-git-main-pranaya-reddys-projects.vercel.app,https://chat.nagilla.me,https://nagilla.me,https://www.nagilla.me
   ```
8. Click **Save Changes**
9. Wait for redeploy

### After Redeploy:

Check logs immediately for:
```
Using ALLOWED_ORIGINS from environment: https://...
```

Then run:
```bash
./debug-cors.sh
```

Should now show: `✅ CORS is configured correctly!`

---

## Common Issues

### Issue 1: Variable Shows in Dashboard but Not in Logs

**Cause:** Service cached the old value
**Fix:** Manual redeploy or restart service

### Issue 2: Logs Show Old Value

**Cause:** You're looking at old logs
**Fix:** Scroll to bottom of logs (most recent), or clear logs and redeploy

### Issue 3: Says "Variable not found"

**Cause:** Variable name is misspelled
**Fix:** Must be exactly `ALLOWED_ORIGINS` (all caps, underscore)

---

## What to Do Next

1. **Check API Gateway logs first** (most important service)
2. If ALLOWED_ORIGINS is not showing in logs → **Delete and re-add** the variable
3. After re-adding → **Manual redeploy**
4. Wait 2-3 minutes → **Run `./debug-cors.sh`**
5. If still failing → **Share screenshots** of Environment + Logs pages

Let me know what you see in the logs and I'll help you fix it!
