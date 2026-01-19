# Portfolio Integration Guide - nagilla.me

## Adding ChatEngine Link to Your Portfolio

### Option 1: Simple External Link (Recommended)

Add this to your portfolio HTML/React:

```html
<!-- HTML Example -->
<a
  href="https://chat-engine-git-main-pranaya-reddys-projects.vercel.app"
  target="_blank"
  rel="noopener noreferrer"
  class="project-link"
>
  ChatEngine - Multi-Model AI Chat
</a>
```

```jsx
// React Example
<a
  href="https://chat-engine-git-main-pranaya-reddys-projects.vercel.app"
  target="_blank"
  rel="noopener noreferrer"
  className="project-link"
>
  <div className="project-card">
    <h3>ChatEngine</h3>
    <p>Advanced Multi-Model AI Chat Platform</p>
    <span className="tech-stack">React • FastAPI • PostgreSQL • Groq AI</span>
  </div>
</a>
```

**Key attributes:**
- `target="_blank"` - Opens in new tab
- `rel="noopener noreferrer"` - Security best practice

### Option 2: Fancy Button/Card

```jsx
// Portfolio Component Example
export const ProjectCard = () => {
  return (
    <div className="project-card">
      <div className="project-header">
        <h3>ChatEngine</h3>
        <span className="badge">Live</span>
      </div>

      <p className="project-description">
        Multi-model AI chat platform that evaluates 6 AI models in parallel,
        scores each response, and delivers the best answer to users.
      </p>

      <div className="project-features">
        <span>✨ Intelligent Model Selection</span>
        <span>📊 Response Scoring (1-10)</span>
        <span>🔄 Real-time Streaming</span>
        <span>👥 Guest & User Modes</span>
      </div>

      <div className="project-tech">
        <span>React</span>
        <span>TypeScript</span>
        <span>FastAPI</span>
        <span>PostgreSQL</span>
        <span>Groq API</span>
        <span>WebSockets</span>
      </div>

      <div className="project-links">
        <a
          href="https://chat-engine-git-main-pranaya-reddys-projects.vercel.app"
          target="_blank"
          rel="noopener noreferrer"
          className="btn-primary"
        >
          Try Live Demo →
        </a>
        <a
          href="https://github.com/pnagilla/ChatEngine"
          target="_blank"
          rel="noopener noreferrer"
          className="btn-secondary"
        >
          View Code
        </a>
      </div>
    </div>
  );
};
```

### Option 3: Embedded Preview (Advanced)

If you want to show a preview on your portfolio:

```jsx
export const ChatEnginePreview = () => {
  const [showPreview, setShowPreview] = useState(false);

  return (
    <div className="project-preview">
      <img
        src="/chatengine-screenshot.png"
        alt="ChatEngine Interface"
        onClick={() => setShowPreview(true)}
        className="preview-image"
      />

      {showPreview && (
        <div className="modal">
          <div className="modal-content">
            <button onClick={() => setShowPreview(false)}>✕</button>
            <iframe
              src="https://chat-engine-git-main-pranaya-reddys-projects.vercel.app"
              title="ChatEngine Preview"
              width="100%"
              height="600px"
              frameBorder="0"
            />
            <a
              href="https://chat-engine-git-main-pranaya-reddys-projects.vercel.app"
              target="_blank"
              rel="noopener noreferrer"
              className="full-screen-link"
            >
              Open in New Tab →
            </a>
          </div>
        </div>
      )}
    </div>
  );
};
```

---

## CORS Configuration

To allow your portfolio (nagilla.me) to interact with ChatEngine APIs (if needed):

### Current Setup
ChatEngine is already configured to accept requests from:
- `https://chat-engine-git-main-pranaya-reddys-projects.vercel.app`

### To Add nagilla.me:

**If you need API access from your portfolio** (probably not needed for simple links):

1. Go to Render Dashboard: https://dashboard.render.com/
2. For each service (api-gateway, websocket, user-service, conversation-service):
   - Click service → Environment
   - Find `ALLOWED_ORIGINS` variable
   - Update to:
   ```
   https://chat-engine-git-main-pranaya-reddys-projects.vercel.app,https://nagilla.me,https://www.nagilla.me
   ```
   - Save and redeploy

**Note:** This is only needed if you're making API calls from nagilla.me to ChatEngine backend. For simple links that open in new tabs, CORS is not required.

---

## Recommended Project Description

Use this on your portfolio:

### Short Version (Card)
```
ChatEngine - Multi-Model AI Chat
Intelligent chat platform that evaluates 6 AI models in parallel and delivers the best response.
```

### Medium Version (Expanded Card)
```
ChatEngine - Multi-Model AI Chat Platform

An advanced AI chat application that queries 6 different AI models simultaneously,
evaluates each response with a scoring system, and presents the best answer to users.

Features:
• Real-time streaming responses
• Intelligent model selection with scoring
• Guest mode and user authentication
• Conversation persistence
• Alternative response viewing

Tech: React, TypeScript, FastAPI, PostgreSQL, Redis, WebSockets, Groq API
```

### Long Version (Project Page)
```
# ChatEngine - Multi-Model AI Chat Platform

## Overview
ChatEngine is an advanced AI chat application that leverages multiple AI models to provide
the best possible responses to user queries. Unlike traditional single-model chatbots,
ChatEngine evaluates responses from 6 different AI models in parallel and uses an
intelligent scoring system to select the optimal answer.

## Key Features

### Intelligent Model Selection
- Queries 6 AI models simultaneously (Llama 3.3 70B, Llama 4 Maverick, Llama 4 Scout, Qwen3, Kimi K2, Llama 3.1 8B)
- Each model scores its own response (1-10 scale)
- Automatic selection of highest-scoring response
- Transparent scoring visible on hover

### Real-Time Streaming
- Token-by-token response streaming via WebSockets
- Progress indicators during model evaluation
- Smooth, responsive user experience

### Flexible Modes
- **Auto Mode**: Evaluates all models, selects best (quality-focused)
- **Manual Mode**: User selects specific model (speed-focused)
- **Guest Mode**: No authentication required
- **User Mode**: Full conversation persistence

### Advanced Features
- View alternative responses from other models
- Complete conversation history
- Model performance analytics
- Rate limiting for fair usage

## Architecture

**Frontend**: React, TypeScript, Vite, TailwindCSS, React Router
**Backend**: Python, FastAPI, WebSockets, Microservices
**Database**: PostgreSQL (Neon), Redis (Upstash)
**AI Provider**: Groq API
**Deployment**: Vercel (Frontend), Render (Backend)

## Technical Highlights

### Microservices Architecture
- API Gateway for request routing
- Dedicated WebSocket service for real-time chat
- Separate User and Conversation services
- Horizontal scalability

### Performance Optimization
- Parallel model querying (asyncio)
- Response caching (Redis)
- Connection pooling
- Rate limiting per user

### Security
- JWT authentication
- CORS protection
- Rate limiting (per-user and global)
- Input validation and sanitization
- Security headers (CSP, HSTS, etc.)

## Live Demo
Try it now: [ChatEngine](https://chat-engine-git-main-pranaya-reddys-projects.vercel.app)

## Source Code
View on GitHub: [ChatEngine Repository](https://github.com/pnagilla/ChatEngine)
```

---

## Custom Domain Setup (Optional)

If you want ChatEngine on a subdomain like `chat.nagilla.me`:

### 1. Add Subdomain in Vercel
1. Vercel Dashboard → ChatEngine Project → Settings → Domains
2. Add domain: `chat.nagilla.me`
3. Vercel will provide DNS records

### 2. Update DNS (Your Domain Registrar)
Add these records to nagilla.me DNS:

```
Type: CNAME
Name: chat
Value: cname.vercel-dns.com
```

### 3. Update CORS in Render
Update `ALLOWED_ORIGINS` in all Render services:
```
https://chat.nagilla.me,https://nagilla.me,https://www.nagilla.me
```

### 4. Update Frontend Environment Variables
In Vercel:
- No changes needed (automatic)

---

## Example Portfolio HTML

### Minimal Example
```html
<section class="projects">
  <div class="project">
    <h3>ChatEngine</h3>
    <p>Multi-model AI chat with intelligent response selection</p>
    <a href="https://chat-engine-git-main-pranaya-reddys-projects.vercel.app"
       target="_blank"
       rel="noopener noreferrer">
      View Project →
    </a>
  </div>
</section>
```

### With Screenshot
```html
<section class="projects">
  <div class="project-card">
    <img src="/images/chatengine-preview.png" alt="ChatEngine Screenshot">
    <div class="project-info">
      <h3>ChatEngine</h3>
      <p>Advanced AI chat platform with multi-model evaluation</p>
      <div class="tech-stack">
        <span>React</span>
        <span>FastAPI</span>
        <span>PostgreSQL</span>
        <span>Groq AI</span>
      </div>
      <div class="links">
        <a href="https://chat-engine-git-main-pranaya-reddys-projects.vercel.app"
           target="_blank"
           rel="noopener noreferrer"
           class="btn-primary">
          Live Demo
        </a>
        <a href="https://github.com/pnagilla/ChatEngine"
           target="_blank"
           rel="noopener noreferrer"
           class="btn-secondary">
          GitHub
        </a>
      </div>
    </div>
  </div>
</section>
```

---

## Testing the Integration

1. **Add link to your portfolio** (nagilla.me)
2. **Deploy portfolio changes**
3. **Test the link:**
   - Click link → Should open ChatEngine in new tab
   - Try guest mode
   - Register/login
   - Send a message
   - Verify everything works

4. **Verify target="_blank" works:**
   - Portfolio tab should stay open
   - ChatEngine opens in new tab
   - Both tabs functional

---

## Need Help?

If you encounter any issues:
1. Check browser console for errors
2. Verify link URL is correct
3. Test link in incognito mode
4. Ensure CORS is configured (if using APIs)

---

**Your ChatEngine is live and ready to showcase!** 🎉
