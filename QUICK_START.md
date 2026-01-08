# Quick Start Guide - Enable Real AI in 5 Minutes

This guide will help you enable real AI responses using Groq (free) in just a few minutes.

## 📋 Summary - What You'll Do

```
1. Go to https://console.groq.com/keys
   ↓
2. Sign up (Google/GitHub/Email)
   ↓
3. Click "Create API Key" → Copy the key (starts with gsk_)
   ↓
4. Edit .env file in ChatEngine folder
   ↓
5. Set USE_CLOUD_AI=true and paste your API key
   ↓
6. Restart ChatEngine (docker-compose down && docker-compose up)
   ↓
7. Test - You'll see real AI responses!
```

**Time Required:** 5 minutes
**Cost:** FREE (Groq has generous free tier)
**Difficulty:** Easy - just copy/paste

---

## What You'll Need
- 5 minutes of time
- A Google/GitHub account (or email address)
- Internet connection
- Text editor (VS Code, nano, or any editor)

## Step 1: Get Your Free Groq API Key

### 1.1 Visit Groq Console
Open your browser and go to:
```
https://console.groq.com/keys
```

### 1.2 Sign Up (First Time Only)
If you don't have a Groq account yet:

1. Click **"Sign Up"** button
2. Choose your signup method:
   - **Google** (recommended - fastest) - Click "Continue with Google"
   - **GitHub** - Click "Continue with GitHub"
   - **Email** - Enter your email and create a password

3. Complete the signup process
4. You'll be redirected to the Groq Console

### 1.3 Create Your API Key

1. You should now be on the "API Keys" page
   - If not, click **"API Keys"** in the left sidebar

2. Click the **"Create API Key"** button

3. Enter a name for your key:
   ```
   ChatEngine
   ```
   (Or any name you prefer)

4. Click **"Submit"** or **"Create"**

### 1.4 Copy Your API Key

⚠️ **IMPORTANT - Read This:**

1. Your new API key will be displayed on screen
2. It will look like this:
   ```
   gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx
   ```
3. **Copy it immediately** - Click the copy button or select and copy
4. **You can only see it once!** After you close this, you can't retrieve it again
5. Keep it somewhere safe temporarily (you'll use it in the next step)

**Screenshot reference:**
- You'll see a popup or page showing your new key
- There's usually a "Copy" button next to it
- The key always starts with `gsk_`

---

## Step 2: Configure ChatEngine

### 2.1 Locate Your .env File

1. Navigate to your ChatEngine project folder:
   ```bash
   cd /Users/prashanth/Desktop/ChatEngine
   ```

2. Check if you have a `.env` file:
   ```bash
   ls -la | grep .env
   ```

### 2.2 Create .env File (if it doesn't exist)

If you don't see a `.env` file:

```bash
cp .env.example .env
```

### 2.3 Edit the .env File

Open `.env` in your text editor:

**Using VS Code:**
```bash
code .env
```

**Using nano:**
```bash
nano .env
```

**Using any text editor:**
Just open `.env` from your project folder

### 2.4 Add Your Groq API Key

Find these lines in the `.env` file:
```env
USE_CLOUD_AI=false
CLOUD_AI_PROVIDER=mock
GROQ_API_KEY=your-groq-api-key-here
```

Change them to:
```env
USE_CLOUD_AI=true
CLOUD_AI_PROVIDER=groq
GROQ_API_KEY=gsk_your_actual_key_you_copied_from_groq
```

**Example with a fake key:**
```env
USE_CLOUD_AI=true
CLOUD_AI_PROVIDER=groq
GROQ_API_KEY=gsk_AbCdEfGhIjKlMnOpQrStUvWxYz1234567890
```

⚠️ **Important Notes:**
- Replace the entire `your-groq-api-key-here` with your actual key
- Keep the key on the same line
- No spaces around the `=` sign
- Your key should start with `gsk_`
- Don't add quotes around the key

### 2.5 Save the File

- **VS Code**: Press `Cmd+S` (Mac) or `Ctrl+S` (Windows/Linux)
- **nano**: Press `Ctrl+X`, then `Y`, then `Enter`

---

## Step 3: Restart ChatEngine

### 3.1 Stop Running Services

If ChatEngine is already running:

**Using Docker:**
```bash
cd /Users/prashanth/Desktop/ChatEngine
docker-compose down
```

**Using Python directly:**
Press `Ctrl+C` in the terminal where services are running

### 3.2 Start Services with New Configuration

**Using Docker (recommended):**
```bash
# Stop all services first
docker-compose down

# Start services (the .env file will be automatically loaded)
docker-compose up -d
```

**Note:** Docker Compose automatically reads the `.env` file from the project root and passes the variables to containers.

**Using Python directly:**

Terminal 1 - Backend:
```bash
cd backend
python -m services.websocket_service.main
```

Terminal 2 - Frontend:
```bash
cd frontend
npm run dev
```

### 3.3 Wait for Services to Start

You should see output like:
```
✓ WebSocket service started on port 8005
✓ Frontend running at http://localhost:5173
```

---

## Step 4: Test Real AI Responses

### 4.1 Open ChatEngine

1. Open your browser
2. Go to: `http://localhost:5173`
3. Log in (or use Guest mode)

### 4.2 Send a Test Message

1. Click **"New Conversation"**
2. Type a message:
   ```
   Hello! What AI model are you?
   ```
3. Press Enter or click Send

### 4.3 Verify It's Working

✅ **Success indicators:**
- Response appears quickly (Groq is very fast)
- Response is coherent and relevant
- Model name shows: `llama-3.3-70b-versatile` (NOT "Mock AI - Demo Mode")
- Response quality is much better than mock responses

❌ **If you still see "Mock AI":**
- Check Step 5 (Troubleshooting) below

---

## Step 5: Troubleshooting

### Problem: Still seeing "(Mock AI - Demo Mode)"

**Solution:**

1. **Check your .env file:**
   ```bash
   cat .env | grep -E "USE_CLOUD_AI|CLOUD_AI_PROVIDER|GROQ_API_KEY"
   ```

   Should show:
   ```
   USE_CLOUD_AI=true
   CLOUD_AI_PROVIDER=groq
   GROQ_API_KEY=gsk_your_actual_key
   ```

2. **Verify no extra spaces:**
   - No spaces before or after `=`
   - Key should be on one line
   - No quotes around values

3. **Check backend logs:**
   ```bash
   docker-compose logs websocket-service | tail -20
   ```

   Look for:
   - `cloud_ai_streaming` - means it's trying to use Groq ✅
   - `cloud_ai_failed_fallback_to_mock` - means there's an error ❌

### Problem: "GROQ_API_KEY not configured" error

**Solution:**

1. Make sure the key in `.env` starts with `gsk_`
2. Verify the key is not empty or still says `your-groq-api-key-here`
3. Restart services completely:
   ```bash
   docker-compose down
   docker-compose up --build
   ```

### Problem: "Invalid API key" error

**Solution:**

1. Your API key might be incorrect or expired
2. Go back to [https://console.groq.com/keys](https://console.groq.com/keys)
3. Create a new API key
4. Update `.env` with the new key
5. Restart services

### Problem: Services won't start

**Solution:**

1. Make sure Docker is running (if using Docker)
2. Check if ports are available:
   ```bash
   lsof -i :5173  # Frontend
   lsof -i :8005  # WebSocket service
   ```
3. Kill any processes using those ports
4. Try starting again

---

## Step 6: Verify Everything Works

Run through these tests:

### Test 1: Basic Chat
- ✅ Send message: "Hi, how are you?"
- ✅ Get intelligent response
- ✅ Model shows `llama-3.3-70b-versatile`

### Test 2: Guest Mode
- ✅ Logout (if logged in)
- ✅ Click "Continue as Guest"
- ✅ Chat works with real AI
- ✅ Conversations persist on refresh

### Test 3: Conversation Management
- ✅ Create new conversation
- ✅ Rename conversation (click edit icon)
- ✅ Delete conversation (click trash icon)
- ✅ Conversations sorted by most recent

---

## What's Next?

Now that you have real AI working:

### Try Different Models

Edit `.env` to try different Groq models:

**For fastest responses:**
```env
GROQ_DEFAULT_MODEL=gemma2-9b-it
```

**For best quality (default):**
```env
GROQ_DEFAULT_MODEL=llama-3.3-70b-versatile
```

**For long conversations:**
```env
GROQ_DEFAULT_MODEL=mixtral-8x7b-32768
```

### Monitor Your Usage

1. Visit [https://console.groq.com](https://console.groq.com)
2. Check your usage dashboard
3. Groq's free tier is very generous - you'll likely never hit the limit

### Switch Providers (Optional)

Want to try OpenAI or Anthropic instead?

See the detailed guide in [CLOUD_AI_SETUP.md](CLOUD_AI_SETUP.md)

---

## Quick Reference

### .env Configuration for Groq
```env
# Enable Cloud AI
USE_CLOUD_AI=true
CLOUD_AI_PROVIDER=groq
GROQ_API_KEY=gsk_your_actual_api_key_here

# Optional: Change model
GROQ_DEFAULT_MODEL=llama-3.3-70b-versatile
```

### Restart Commands

**Docker:**
```bash
docker-compose down && docker-compose up --build
```

**Python:**
```bash
# Restart backend
cd backend
python -m services.websocket_service.main
```

### Check Logs

**Docker:**
```bash
docker-compose logs websocket-service
docker-compose logs -f websocket-service  # Follow logs
```

**Python:**
Check the terminal where you ran the service

---

## Support

### Having Issues?

1. Check [CLOUD_AI_SETUP.md](CLOUD_AI_SETUP.md) for detailed troubleshooting
2. Check backend logs for error messages
3. Verify your API key is valid at [https://console.groq.com/keys](https://console.groq.com/keys)

### Common Gotchas

- ❌ Forgot to restart services after changing `.env`
- ❌ Extra spaces in `.env` file (should be `KEY=value` not `KEY = value`)
- ❌ API key doesn't start with `gsk_`
- ❌ Copied API key name instead of actual key value
- ❌ `.env` file in wrong directory (should be in project root)

---

## Success! 🎉

If you see real AI responses with the model name `llama-3.3-70b-versatile`, you're all set!

You now have:
- ✅ Free, fast AI responses from Groq
- ✅ Unlimited conversations (within Groq's generous limits)
- ✅ Guest mode with real AI
- ✅ All conversation management features working
- ✅ Automatic fallback to Mock AI if Groq is unavailable

**Enjoy your ChatEngine with real AI!** 🚀
