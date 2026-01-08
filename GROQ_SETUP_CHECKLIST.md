# Groq API Setup Checklist

Use this checklist to quickly set up Groq AI for ChatEngine.

## ✅ Checklist

### Part 1: Get API Key from Groq

- [ ] **Step 1:** Open browser and go to https://console.groq.com/keys

- [ ] **Step 2:** Create account (if needed)
  - [ ] Click "Sign Up"
  - [ ] Choose: Google / GitHub / Email
  - [ ] Complete signup

- [ ] **Step 3:** Access API Keys page
  - [ ] Should see "API Keys" page
  - [ ] If not, click "API Keys" in sidebar

- [ ] **Step 4:** Create new API key
  - [ ] Click "Create API Key" button
  - [ ] Enter name: `ChatEngine`
  - [ ] Click "Submit"

- [ ] **Step 5:** Copy your API key
  - [ ] Key appears on screen (starts with `gsk_`)
  - [ ] Click copy button OR select and copy
  - [ ] ⚠️ Save it somewhere temporarily
  - [ ] ⚠️ You can only see it once!

### Part 2: Configure ChatEngine

- [ ] **Step 6:** Navigate to ChatEngine folder
  ```bash
  cd /Users/prashanth/Desktop/ChatEngine
  ```

- [ ] **Step 7:** Create/edit .env file
  - [ ] Check if .env exists: `ls -la .env`
  - [ ] If not, copy from example: `cp .env.example .env`
  - [ ] Open .env in text editor

- [ ] **Step 8:** Update .env file
  - [ ] Find line: `USE_CLOUD_AI=false`
  - [ ] Change to: `USE_CLOUD_AI=true`
  - [ ] Find line: `CLOUD_AI_PROVIDER=mock`
  - [ ] Change to: `CLOUD_AI_PROVIDER=groq`
  - [ ] Find line: `GROQ_API_KEY=your-groq-api-key-here`
  - [ ] Replace with: `GROQ_API_KEY=gsk_your_actual_key`
  - [ ] Paste the key you copied from Groq
  - [ ] ⚠️ No spaces around `=`
  - [ ] ⚠️ No quotes around the key
  - [ ] Save the file

- [ ] **Step 9:** Verify .env configuration
  ```bash
  cat .env | grep -E "USE_CLOUD_AI|CLOUD_AI_PROVIDER|GROQ_API_KEY"
  ```
  Should show:
  ```
  USE_CLOUD_AI=true
  CLOUD_AI_PROVIDER=groq
  GROQ_API_KEY=gsk_...your actual key...
  ```

### Part 3: Restart and Test

- [ ] **Step 10:** Stop ChatEngine
  ```bash
  docker-compose down
  ```

- [ ] **Step 11:** Start ChatEngine
  ```bash
  docker-compose up --build
  ```

- [ ] **Step 12:** Wait for services to start
  - [ ] See "WebSocket service started" message
  - [ ] No error messages in logs

- [ ] **Step 13:** Open ChatEngine
  - [ ] Browser: http://localhost:5173
  - [ ] Login or use Guest mode

- [ ] **Step 14:** Test with a message
  - [ ] Click "New Conversation"
  - [ ] Send: "Hello! What AI model are you?"
  - [ ] Wait for response

- [ ] **Step 15:** Verify it's working
  - [ ] Response appears quickly
  - [ ] Response is intelligent and relevant
  - [ ] Model name shows: `llama-3.3-70b-versatile`
  - [ ] Does NOT show: "(Mock AI - Demo Mode)"

## ✅ Success Criteria

Your setup is complete when:
- ✅ Messages get real AI responses
- ✅ Responses are fast (Groq is very quick)
- ✅ Model name is `llama-3.3-70b-versatile`
- ✅ No "Mock AI" in the model name
- ✅ Guest mode works with real AI
- ✅ Conversations save and load correctly

## ❌ Troubleshooting

If something doesn't work, check:

### Still seeing "Mock AI - Demo Mode"?
- [ ] Check .env file: `cat .env | grep USE_CLOUD_AI`
  - Should be: `USE_CLOUD_AI=true` (not false)
- [ ] Check provider: `cat .env | grep CLOUD_AI_PROVIDER`
  - Should be: `CLOUD_AI_PROVIDER=groq` (not mock)
- [ ] Restart services: `docker-compose down && docker-compose up`

### "GROQ_API_KEY not configured" error?
- [ ] Check API key in .env: `cat .env | grep GROQ_API_KEY`
  - Should start with: `GROQ_API_KEY=gsk_`
  - Should NOT be: `GROQ_API_KEY=your-groq-api-key-here`
- [ ] No spaces before/after `=`
- [ ] Restart services after changing .env

### "Invalid API key" error?
- [ ] Go to https://console.groq.com/keys
- [ ] Create a new API key
- [ ] Copy the new key
- [ ] Update .env with new key
- [ ] Restart services

### Services won't start?
- [ ] Check Docker is running
- [ ] Check ports not in use:
  ```bash
  lsof -i :5173  # Frontend
  lsof -i :8005  # WebSocket
  ```
- [ ] Kill any conflicting processes
- [ ] Try: `docker-compose down && docker-compose up --build`

## 📚 Additional Resources

- **Detailed Guide:** [QUICK_START.md](QUICK_START.md)
- **Full Documentation:** [CLOUD_AI_SETUP.md](CLOUD_AI_SETUP.md)
- **Technical Details:** [INTEGRATION_SUMMARY.md](INTEGRATION_SUMMARY.md)
- **Groq Console:** https://console.groq.com
- **Groq Documentation:** https://console.groq.com/docs

## 💡 Tips

1. **Free Tier:** Groq's free tier is very generous - you likely won't hit limits
2. **Fast:** Groq is one of the fastest AI providers available
3. **Models:** You can change models in .env using `GROQ_DEFAULT_MODEL`
4. **Monitoring:** Check usage at https://console.groq.com
5. **Fallback:** If Groq fails, ChatEngine automatically uses Mock AI

## 🎉 Done!

Once all checkboxes are checked, you have successfully set up ChatEngine with real AI!

**Total time:** ~5 minutes
**Cost:** FREE
**Result:** Production-ready AI chat with real responses

Enjoy your ChatEngine! 🚀
