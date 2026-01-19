# Vercel Frontend Environment Variables Setup

## Backend Service URLs (From Render)

Copy these URLs exactly as they are:

```
VITE_API_GATEWAY_URL=https://chatengine-api-gateway.onrender.com
VITE_WEBSOCKET_URL=wss://chatengine-websocket.onrender.com
VITE_USER_SERVICE_URL=https://chatengine-user-service.onrender.com
VITE_CONVERSATION_SERVICE_URL=https://chatengine-conversation-service.onrender.com
```

## Steps to Add Environment Variables in Vercel

1. **Go to Vercel Dashboard**
   - Navigate to: https://vercel.com/dashboard
   - Select your **ChatEngine** project

2. **Open Settings**
   - Click on **Settings** tab at the top
   - Click on **Environment Variables** in the left sidebar

3. **Add Each Variable**

   For each variable below, click "Add New" and enter:

   ### Variable 1: API Gateway URL
   - **Key:** `VITE_API_GATEWAY_URL`
   - **Value:** `https://chatengine-api-gateway.onrender.com`
   - **Environment:** Production, Preview, Development (check all)
   - Click **Save**

   ### Variable 2: WebSocket URL
   - **Key:** `VITE_WEBSOCKET_URL`
   - **Value:** `wss://chatengine-websocket.onrender.com`
   - **Environment:** Production, Preview, Development (check all)
   - Click **Save**

   ### Variable 3: User Service URL
   - **Key:** `VITE_USER_SERVICE_URL`
   - **Value:** `https://chatengine-user-service.onrender.com`
   - **Environment:** Production, Preview, Development (check all)
   - Click **Save**

   ### Variable 4: Conversation Service URL
   - **Key:** `VITE_CONVERSATION_SERVICE_URL`
   - **Value:** `https://chatengine-conversation-service.onrender.com`
   - **Environment:** Production, Preview, Development (check all)
   - Click **Save**

4. **Redeploy Frontend**
   - Go to **Deployments** tab
   - Find the latest deployment
   - Click the **three dots (...)** menu
   - Click **Redeploy**
   - Select **Use existing Build Cache** or **Rebuild**

## Important Notes

### WebSocket URL Format
- Use `wss://` (WebSocket Secure) instead of `https://`
- This is required for secure WebSocket connections from the browser

### CORS Configuration
- The backend services are already configured to accept requests from:
  ```
  https://chat-engine-git-main-pranaya-reddys-projects.vercel.app
  ```
- If your Vercel deployment URL is different, update the `ALLOWED_ORIGINS` environment variable in all Render services

### Render Free Tier Important Notes
- **Cold Start Delay:** Services spin down after 15 minutes of inactivity
- **First Request:** May take 30-60 seconds to respond after waking up
- **Recommendation:** Use a service like [UptimeRobot](https://uptimerobot.com/) to ping your services every 5-10 minutes to keep them warm

## Testing the Connection

After adding environment variables and redeploying:

1. **Open Browser Console**
   - Go to your Vercel app URL
   - Open Developer Tools (F12)
   - Go to Console tab

2. **Check for Errors**
   - Look for CORS errors
   - Look for connection errors
   - Look for 404 or 503 errors

3. **Test Registration/Login**
   - Try to register a new account
   - Try to log in
   - Check if the chat interface loads

## Troubleshooting

### CORS Errors
If you see CORS errors in the browser console:
- Verify the Vercel deployment URL matches `ALLOWED_ORIGINS` in Render
- Check that all backend services have the same `ALLOWED_ORIGINS` value

### 503 Service Unavailable
- Services might be spinning up (wait 30-60 seconds)
- Check Render dashboard to ensure services are "Live"
- Check service logs for errors

### Connection Refused
- Verify environment variables are spelled correctly
- Ensure URLs don't have trailing slashes
- Check that frontend code is using these environment variables

### WebSocket Connection Failed
- Ensure you're using `wss://` not `https://`
- Check browser console for specific error messages
- Verify `chatengine-websocket` service is running on Render

## Next Steps After Setup

1. ✅ Test user registration
2. ✅ Test user login
3. ✅ Test chat functionality
4. ✅ Test conversation creation
5. ✅ Test message sending/receiving
6. ✅ Verify AI responses are working (Groq API)

---

**Last Updated:** January 18, 2026
