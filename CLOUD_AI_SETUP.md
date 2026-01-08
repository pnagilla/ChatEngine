# Cloud AI Setup Guide

This guide explains how to configure ChatEngine to use real AI models from cloud providers instead of Mock AI.

## Overview

ChatEngine supports three cloud AI providers:
- **Groq** - Fast inference with Llama models
- **OpenAI** - GPT models
- **Anthropic** - Claude models

By default, ChatEngine uses Mock AI (simulated responses) for development without requiring API keys or model downloads.

## Quick Start

### 1. Get API Keys

Choose one or more providers and obtain API keys:

#### Groq (Recommended for Fast & Free)

**Step-by-step instructions:**

1. **Visit Groq Console**
   - Go to [https://console.groq.com/keys](https://console.groq.com/keys)
   - If you see a login page, you need to create an account first

2. **Create Account (if needed)**
   - Click "Sign Up" or "Create Account"
   - You can sign up with:
     - Google account (recommended - fastest)
     - GitHub account
     - Email and password
   - Complete the registration process

3. **Access API Keys Page**
   - After logging in, you'll be redirected to the console
   - Click on "API Keys" in the left sidebar (or you'll already be there)
   - You should see the "API Keys" page

4. **Create New API Key**
   - Click the "Create API Key" button
   - Give your key a name (e.g., "ChatEngine" or "Development")
   - Click "Submit" or "Create"

5. **Copy Your API Key**
   - A new API key will be generated and displayed
   - **IMPORTANT**: Copy the key immediately - it starts with `gsk_`
   - The key will look like: `gsk_xxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxxx`
   - **You won't be able to see it again!** Save it somewhere safe temporarily

6. **Save the Key**
   - Keep the key in a secure location temporarily
   - You'll add it to your `.env` file in the next step
   - Do NOT share this key or commit it to Git

#### OpenAI
1. Visit [https://platform.openai.com/api-keys](https://platform.openai.com/api-keys)
2. Sign up and add payment method (paid service)
3. Create a new API key
4. Copy the key (starts with `sk-...`)

#### Anthropic
1. Visit [https://console.anthropic.com/settings/keys](https://console.anthropic.com/settings/keys)
2. Sign up and add payment method (paid service)
3. Create a new API key
4. Copy the key (starts with `sk-ant-...`)

### 2. Configure Environment Variables

1. Copy the example environment file:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` and add your API key:

   **For Groq:**
   ```env
   USE_CLOUD_AI=true
   CLOUD_AI_PROVIDER=groq
   GROQ_API_KEY=gsk_your_actual_api_key_here
   ```

   **For OpenAI:**
   ```env
   USE_CLOUD_AI=true
   CLOUD_AI_PROVIDER=openai
   OPENAI_API_KEY=sk-your_actual_api_key_here
   ```

   **For Anthropic:**
   ```env
   USE_CLOUD_AI=true
   CLOUD_AI_PROVIDER=anthropic
   ANTHROPIC_API_KEY=sk-ant-your_actual_api_key_here
   ```

### 3. Restart Services

Restart the backend services to apply the new configuration:

```bash
# Stop all services
docker-compose down

# Rebuild and start (if using Docker)
docker-compose up --build

# OR if running locally
cd backend
python -m services.websocket_service.main
```

### 4. Test

1. Open the ChatEngine frontend
2. Start a new conversation
3. Send a message
4. You should now see real AI responses instead of mock responses
5. The model name will no longer show "(Mock AI - Demo Mode)"

## Supported Models

### Groq Models
- `llama-3.3-70b-versatile` (default) - Fast, balanced performance
- `mixtral-8x7b-32768` - Great for long contexts
- `gemma2-9b-it` - Smaller, faster model

### OpenAI Models
- `gpt-4o-mini` (default) - Balanced cost and performance
- `gpt-4o` - Most capable model
- `gpt-3.5-turbo` - Fast and economical

### Anthropic Models
- `claude-3-5-sonnet-20241022` (default) - Latest and most capable
- `claude-3-5-haiku-20241022` - Fast and economical
- `claude-3-opus-20240229` - Most powerful for complex tasks

## Advanced Configuration

### Change Default Model

Edit `.env`:
```env
# For Groq
GROQ_DEFAULT_MODEL=mixtral-8x7b-32768

# For OpenAI
OPENAI_DEFAULT_MODEL=gpt-4o

# For Anthropic
ANTHROPIC_DEFAULT_MODEL=claude-3-5-haiku-20241022
```

### Fallback Behavior

If Cloud AI fails (network issue, invalid key, rate limit), ChatEngine automatically falls back to Mock AI with a warning in the logs:

```
cloud_ai_failed_fallback_to_mock: error=...
```

### Switch Back to Mock AI

To disable cloud AI and use only Mock AI:

```env
USE_CLOUD_AI=false
CLOUD_AI_PROVIDER=mock
```

## Troubleshooting

### "GROQ_API_KEY not configured" Error

**Solution:** Make sure your `.env` file has:
```env
USE_CLOUD_AI=true
CLOUD_AI_PROVIDER=groq
GROQ_API_KEY=gsk_your_actual_key
```

And restart the services.

### API Key Invalid Error

**Solution:**
1. Verify your API key is correct and not expired
2. Check the provider's console for key status
3. Ensure no extra spaces in the `.env` file
4. For OpenAI/Anthropic, verify billing is set up

### Rate Limit Errors

**Solution:**
1. Groq has generous free tier limits - wait a few minutes
2. OpenAI/Anthropic - upgrade your plan or wait for limit reset
3. Consider switching to a different provider temporarily

### Responses Still Show "Mock AI"

**Solution:**
1. Verify `USE_CLOUD_AI=true` in `.env`
2. Check backend logs for errors:
   ```bash
   docker-compose logs websocket-service
   ```
3. Restart all services
4. Clear browser cache and refresh

### Connection Timeout

**Solution:**
1. Check your internet connection
2. Verify the provider's API is accessible (not blocked by firewall)
3. Try a different provider

## Cost Considerations

### Free Tier
- **Groq**: Generous free tier with fast inference
- **OpenAI**: No free tier, pay per token
- **Anthropic**: No free tier, pay per token

### Estimated Costs (as of 2024)
- **Groq**: Free for most use cases
- **OpenAI (gpt-4o-mini)**: ~$0.15 per 1M input tokens, ~$0.60 per 1M output tokens
- **Anthropic (claude-3-5-sonnet)**: ~$3 per 1M input tokens, ~$15 per 1M output tokens

**Tip:** Start with Groq for free, high-quality responses.

## Security Best Practices

1. **Never commit `.env` to Git** - It contains your API keys
2. **Use environment variables** - Don't hardcode keys in code
3. **Rotate keys regularly** - Generate new keys every few months
4. **Monitor usage** - Check provider dashboards for unexpected usage
5. **Set spending limits** - Configure budget alerts on provider dashboards

## Guest Mode

Guest mode works with both Mock AI and Cloud AI:
- When `USE_CLOUD_AI=true`, guest users get real AI responses
- Conversations are still stored in sessionStorage (cleared on tab close)
- No user authentication required

## Support

For issues related to:
- **ChatEngine Configuration**: Check backend logs and `.env` file
- **Provider API Issues**: Contact the provider's support
- **General Questions**: Open an issue on the ChatEngine repository
