# ChatEngine Integration for nagilla.me

Integration guide for adding ChatEngine to your personal portfolio website.

---

## Integration Method: Link with New Tab

Since you want a clickable link that opens ChatEngine in a new tab, here's how to add it to your portfolio.

---

## Step 1: Add ChatEngine to Your Projects Section

### Option A: Add to Projects Grid (Recommended)

Add this to your `index.html` in the projects section:

```html
<!-- ChatEngine Project Card -->
<div class="project-card" data-aos="fade-up">
    <div class="project-header">
        <h3>🤖 ChatEngine</h3>
        <span class="badge badge-live">Live</span>
    </div>

    <p class="project-description">
        Multi-model AI chat platform powered by 6 state-of-the-art language models.
        Features intelligent model selection, real-time streaming, and secure authentication.
    </p>

    <div class="project-tech">
        <span class="tech-tag">React</span>
        <span class="tech-tag">FastAPI</span>
        <span class="tech-tag">PostgreSQL</span>
        <span class="tech-tag">WebSocket</span>
        <span class="tech-tag">Docker</span>
        <span class="tech-tag">Groq AI</span>
    </div>

    <div class="project-links">
        <a href="https://YOUR-VERCEL-URL.vercel.app"
           target="_blank"
           rel="noopener noreferrer"
           class="btn btn-primary">
            Launch App →
        </a>
        <a href="https://github.com/pnagilla/ChatEngine"
           target="_blank"
           rel="noopener noreferrer"
           class="btn btn-secondary">
            View Code
        </a>
    </div>
</div>
```

**Replace `YOUR-VERCEL-URL` with your actual Vercel deployment URL after Phase 2**

---

### Option B: Add to Hero Section (More Prominent)

If you want ChatEngine featured prominently in your three-column hero layout:

```html
<!-- Add to one of your hero columns -->
<div class="hero-column" onclick="openChatEngine()">
    <div class="column-icon">🤖</div>
    <h3>ChatEngine</h3>
    <p>AI-Powered Chat Platform</p>
    <span class="badge badge-live pulse">Try Now</span>
</div>
```

And add this JavaScript to your `js/main.js`:

```javascript
// ChatEngine launcher
function openChatEngine() {
    window.open('https://YOUR-VERCEL-URL.vercel.app', '_blank', 'noopener,noreferrer');
}
```

---

### Option C: Add to Navigation Menu

Add ChatEngine to your top navigation:

```html
<nav class="navbar">
    <ul class="nav-links">
        <li><a href="#about">About</a></li>
        <li><a href="#projects">Projects</a></li>
        <li><a href="#contact">Contact</a></li>
        <li>
            <a href="https://YOUR-VERCEL-URL.vercel.app"
               target="_blank"
               rel="noopener noreferrer"
               class="nav-highlight">
                ChatEngine ✨
            </a>
        </li>
    </ul>
</nav>
```

---

## Step 2: Add Custom Styling (Optional)

Add this to your `css/style.css` to style the ChatEngine elements:

```css
/* ChatEngine Project Card Styles */
.project-card {
    background: linear-gradient(135deg, #1a1a2e 0%, #16213e 100%);
    border-radius: 16px;
    padding: 2rem;
    box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3);
    transition: transform 0.3s ease, box-shadow 0.3s ease;
    border: 1px solid rgba(255, 255, 255, 0.1);
}

.project-card:hover {
    transform: translateY(-8px);
    box-shadow: 0 16px 48px rgba(0, 100, 255, 0.2);
    border-color: rgba(0, 100, 255, 0.3);
}

.project-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 1rem;
}

.project-header h3 {
    margin: 0;
    font-size: 1.5rem;
    color: #ffffff;
}

.badge-live {
    background: linear-gradient(135deg, #00ff88 0%, #00cc66 100%);
    color: #000;
    padding: 0.25rem 0.75rem;
    border-radius: 12px;
    font-size: 0.75rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.5px;
}

.project-description {
    color: rgba(255, 255, 255, 0.8);
    line-height: 1.6;
    margin-bottom: 1.5rem;
}

.project-tech {
    display: flex;
    flex-wrap: wrap;
    gap: 0.5rem;
    margin-bottom: 1.5rem;
}

.tech-tag {
    background: rgba(0, 100, 255, 0.15);
    border: 1px solid rgba(0, 100, 255, 0.3);
    color: #66b3ff;
    padding: 0.25rem 0.75rem;
    border-radius: 8px;
    font-size: 0.85rem;
    font-weight: 500;
}

.project-links {
    display: flex;
    gap: 1rem;
}

.btn-primary {
    background: linear-gradient(135deg, #0066ff 0%, #0052cc 100%);
    color: white;
    padding: 0.75rem 1.5rem;
    border-radius: 8px;
    text-decoration: none;
    font-weight: 600;
    transition: all 0.3s ease;
    display: inline-flex;
    align-items: center;
    gap: 0.5rem;
}

.btn-primary:hover {
    background: linear-gradient(135deg, #0052cc 0%, #003d99 100%);
    transform: translateX(4px);
}

.btn-secondary {
    background: transparent;
    color: #66b3ff;
    padding: 0.75rem 1.5rem;
    border-radius: 8px;
    border: 2px solid rgba(0, 100, 255, 0.3);
    text-decoration: none;
    font-weight: 600;
    transition: all 0.3s ease;
}

.btn-secondary:hover {
    background: rgba(0, 100, 255, 0.1);
    border-color: rgba(0, 100, 255, 0.5);
}

/* Navigation highlight for ChatEngine */
.nav-highlight {
    background: linear-gradient(135deg, #ff6b6b 0%, #ff5252 100%);
    padding: 0.5rem 1rem;
    border-radius: 8px;
    color: white !important;
    font-weight: 600;
    transition: all 0.3s ease;
}

.nav-highlight:hover {
    background: linear-gradient(135deg, #ff5252 0%, #ff3838 100%);
    transform: scale(1.05);
}

/* Pulse animation for live badge */
@keyframes pulse {
    0%, 100% {
        opacity: 1;
        transform: scale(1);
    }
    50% {
        opacity: 0.7;
        transform: scale(1.05);
    }
}

.pulse {
    animation: pulse 2s ease-in-out infinite;
}
```

---

## Step 3: Add Metadata for Social Sharing

Add these meta tags to your `<head>` section in `index.html`:

```html
<!-- Open Graph / Facebook -->
<meta property="og:type" content="website">
<meta property="og:url" content="https://nagilla.me/">
<meta property="og:title" content="Prashanth Nagilla - Software Engineer">
<meta property="og:description" content="Full-stack developer specializing in AI/ML applications. Check out my ChatEngine - a multi-model AI chat platform.">
<meta property="og:image" content="https://nagilla.me/images/chatengine-preview.png">

<!-- Twitter -->
<meta property="twitter:card" content="summary_large_image">
<meta property="twitter:url" content="https://nagilla.me/">
<meta property="twitter:title" content="Prashanth Nagilla - Software Engineer">
<meta property="twitter:description" content="Full-stack developer specializing in AI/ML applications. Check out my ChatEngine - a multi-model AI chat platform.">
<meta property="twitter:image" content="https://nagilla.me/images/chatengine-preview.png">
```

---

## Step 4: Create Preview Image (Optional)

Create a screenshot of ChatEngine (1200x630px) and save it as `images/chatengine-preview.png` in your portfolio repo for social media sharing.

---

## Complete Example: Projects Section

Here's a complete example showing how ChatEngine fits with your other projects:

```html
<section id="projects" class="section">
    <div class="container">
        <h2 class="section-title">Featured Projects</h2>

        <div class="projects-grid">

            <!-- ChatEngine - Your Flagship Project -->
            <div class="project-card featured" data-aos="fade-up">
                <div class="project-header">
                    <h3>🤖 ChatEngine</h3>
                    <span class="badge badge-live pulse">Live</span>
                </div>

                <p class="project-description">
                    Production-ready AI chat platform that evaluates 6 state-of-the-art language models
                    in parallel and selects the best response. Features real-time streaming, secure
                    authentication, guest mode, and comprehensive rate limiting.
                </p>

                <div class="project-features">
                    <ul>
                        <li>✅ Multi-model AI evaluation (6 models)</li>
                        <li>✅ Real-time WebSocket streaming</li>
                        <li>✅ Secure JWT authentication</li>
                        <li>✅ Guest mode with sessionStorage</li>
                        <li>✅ Production-grade security</li>
                        <li>✅ Docker microservices architecture</li>
                    </ul>
                </div>

                <div class="project-tech">
                    <span class="tech-tag">React</span>
                    <span class="tech-tag">TypeScript</span>
                    <span class="tech-tag">FastAPI</span>
                    <span class="tech-tag">PostgreSQL</span>
                    <span class="tech-tag">WebSocket</span>
                    <span class="tech-tag">Docker</span>
                    <span class="tech-tag">Groq AI</span>
                    <span class="tech-tag">Zustand</span>
                    <span class="tech-tag">Redis</span>
                </div>

                <div class="project-links">
                    <a href="https://YOUR-VERCEL-URL.vercel.app"
                       target="_blank"
                       rel="noopener noreferrer"
                       class="btn btn-primary">
                        Launch ChatEngine →
                    </a>
                    <a href="https://github.com/pnagilla/ChatEngine"
                       target="_blank"
                       rel="noopener noreferrer"
                       class="btn btn-secondary">
                        <svg width="20" height="20" viewBox="0 0 24 24" fill="currentColor">
                            <path d="M12 0c-6.626 0-12 5.373-12 12 0 5.302 3.438 9.8 8.207 11.387.599.111.793-.261.793-.577v-2.234c-3.338.726-4.033-1.416-4.033-1.416-.546-1.387-1.333-1.756-1.333-1.756-1.089-.745.083-.729.083-.729 1.205.084 1.839 1.237 1.839 1.237 1.07 1.834 2.807 1.304 3.492.997.107-.775.418-1.305.762-1.604-2.665-.305-5.467-1.334-5.467-5.931 0-1.311.469-2.381 1.236-3.221-.124-.303-.535-1.524.117-3.176 0 0 1.008-.322 3.301 1.23.957-.266 1.983-.399 3.003-.404 1.02.005 2.047.138 3.006.404 2.291-1.552 3.297-1.23 3.297-1.23.653 1.653.242 2.874.118 3.176.77.84 1.235 1.911 1.235 3.221 0 4.609-2.807 5.624-5.479 5.921.43.372.823 1.102.823 2.222v3.293c0 .319.192.694.801.576 4.765-1.589 8.199-6.086 8.199-11.386 0-6.627-5.373-12-12-12z"/>
                        </svg>
                        View Code
                    </a>
                </div>
            </div>

            <!-- Your other projects below -->

        </div>
    </div>
</section>
```

---

## Step 5: Update After Deployment

After you complete ChatEngine deployment (Phases 1-6), update these:

1. **Replace placeholder URL:**
   - Find: `https://YOUR-VERCEL-URL.vercel.app`
   - Replace with: Your actual Vercel URL (e.g., `https://chatengine-abc123.vercel.app`)

2. **Test the link:**
   - Click the link on nagilla.me
   - Should open ChatEngine in new tab
   - Should show login/register page

3. **Verify security:**
   - Check browser console (F12) for errors
   - Ensure no mixed content warnings (HTTP/HTTPS)

---

## Step 6: Deploy to GitHub Pages

Once you've added ChatEngine to your portfolio:

```bash
# Navigate to your portfolio repo
cd /path/to/my-portfolio

# Add changes
git add index.html css/style.css

# Commit
git commit -m "Add ChatEngine project to portfolio"

# Push to GitHub Pages
git push origin main
```

Your portfolio will auto-deploy to nagilla.me in 1-2 minutes!

---

## Analytics Tracking (Optional)

If you use Google Analytics, track ChatEngine clicks:

```javascript
// Add to your main.js
document.querySelectorAll('a[href*="chatengine"]').forEach(link => {
    link.addEventListener('click', () => {
        // Google Analytics event
        if (typeof gtag !== 'undefined') {
            gtag('event', 'click', {
                'event_category': 'Project',
                'event_label': 'ChatEngine Launch',
                'value': 1
            });
        }
    });
});
```

---

## Mobile Responsiveness

Ensure ChatEngine card looks good on mobile by adding this to your CSS:

```css
@media (max-width: 768px) {
    .project-card {
        padding: 1.5rem;
    }

    .project-links {
        flex-direction: column;
    }

    .btn-primary,
    .btn-secondary {
        width: 100%;
        justify-content: center;
    }

    .project-tech {
        gap: 0.375rem;
    }

    .tech-tag {
        font-size: 0.75rem;
        padding: 0.2rem 0.6rem;
    }
}
```

---

## SEO Optimization

Add structured data for ChatEngine project:

```html
<script type="application/ld+json">
{
  "@context": "https://schema.org",
  "@type": "SoftwareApplication",
  "name": "ChatEngine",
  "description": "Multi-model AI chat platform powered by 6 state-of-the-art language models",
  "applicationCategory": "WebApplication",
  "operatingSystem": "Web Browser",
  "offers": {
    "@type": "Offer",
    "price": "0",
    "priceCurrency": "USD"
  },
  "creator": {
    "@type": "Person",
    "name": "Prashanth Nagilla",
    "url": "https://nagilla.me"
  },
  "url": "https://YOUR-VERCEL-URL.vercel.app"
}
</script>
```

---

## Quick Reference

**What to add:**
- Project card in projects section
- Styling in CSS
- Update Vercel URL after deployment
- Push to GitHub Pages

**Files to modify:**
- `index.html` (add project card)
- `css/style.css` (add styling)
- `js/main.js` (optional analytics)

**Testing checklist:**
- [ ] Link opens in new tab
- [ ] No console errors
- [ ] Mobile responsive
- [ ] Hover effects work
- [ ] GitHub link works
- [ ] Live badge visible

---

## Need Help?

After deployment, if you encounter any issues:
1. Check browser console for errors
2. Verify CORS settings in Render
3. Test on multiple browsers
4. Check mobile view

---

**Ready to integrate?**

After you deploy ChatEngine (follow DEPLOYMENT_STEPS.md), come back here and:
1. Copy the HTML code above
2. Paste into your `index.html`
3. Replace `YOUR-VERCEL-URL` with actual URL
4. Add CSS styling
5. Push to GitHub Pages
6. Your portfolio at nagilla.me will show ChatEngine! 🚀

---

**Last Updated:** January 2026
**Your Website:** https://nagilla.me
**Integration Type:** New tab link
