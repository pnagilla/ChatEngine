# DNS Setup Guide - chat.nagilla.me on Namecheap

## Current Status
✅ Domain added in Vercel
⏳ DNS configuration needed in Namecheap
⏳ CORS update pending after DNS verification

---

## Step 1: Add CNAME Record in Namecheap

### Login and Navigate
1. Go to https://www.namecheap.com
2. Sign in to your account
3. Click **Domain List** in the left sidebar
4. Find **nagilla.me** and click **MANAGE**
5. Click the **Advanced DNS** tab

### Add the CNAME Record

Click **ADD NEW RECORD** button and enter:

| Field | Value |
|-------|-------|
| **Type** | CNAME Record |
| **Host** | `chat` |
| **Value** | `7d775b650390998a.vercel-dns-017.com` |
| **TTL** | Automatic (or 5 min for faster propagation) |

### Important Notes:
- ⚠️ **Host should be just** `chat` (NOT `chat.nagilla.me`)
- ⚠️ **Value must be exactly** `7d775b650390998a.vercel-dns-017.com` (from your Vercel screenshot)
- ⚠️ Do NOT add a trailing dot (.)
- ⚠️ Do NOT include http:// or https://

### Save the Record
1. Click the **✓** (checkmark) or **Save Changes** button
2. Wait for Namecheap to confirm the record was added

---

## Step 2: Verify DNS Propagation (Wait 5-60 minutes)

### Check DNS Propagation
Open Terminal and run:
```bash
# Check if DNS record exists
nslookup chat.nagilla.me

# Or use dig for more details
dig chat.nagilla.me CNAME
```

**Expected output:**
```
chat.nagilla.me canonical name = 7d775b650390998a.vercel-dns-017.com
```

### Online DNS Checker
Visit: https://dnschecker.org/
- Enter: `chat.nagilla.me`
- Type: CNAME
- Click **Search**
- Should show: `7d775b650390998a.vercel-dns-017.com`

**Propagation time:** Usually 5-30 minutes, can take up to 48 hours in rare cases.

---

## Step 3: Verify in Vercel (After DNS Propagates)

1. Go to https://vercel.com/pranaya-reddys-projects/chat-engine/settings/domains
2. Find **chat.nagilla.me**
3. Wait for status to change from "DNS Change Recommended" to:
   - ✅ **Valid Configuration** (Success!)

**If it stays "Invalid Configuration":**
- Wait longer (DNS might still be propagating)
- Double-check CNAME record in Namecheap
- Ensure no typos in the CNAME value

---

## Step 4: Update CORS Configuration

Once Vercel shows **"Valid Configuration"**, update backend services:

### Update All 4 Render Services

Go to each service and update `ALLOWED_ORIGINS`:

1. **API Gateway**: https://dashboard.render.com/web/srv-ctg8f12j1k6c73csqh90
2. **WebSocket Service**: https://dashboard.render.com/web/srv-ctg8f0t6l47c73cspd3g
3. **User Service**: https://dashboard.render.com/web/srv-ctg8f0d6l47c73cspd1g
4. **Conversation Service**: https://dashboard.render.com/web/srv-ctg8f1aj1k6c73csqh8g

**For each service:**
1. Click **Environment** in left sidebar
2. Find `ALLOWED_ORIGINS` variable
3. Click **Edit**
4. Update value to:
   ```
   https://chat-engine-git-main-pranaya-reddys-projects.vercel.app,https://chat.nagilla.me,https://nagilla.me,https://www.nagilla.me
   ```
5. Click **Save Changes**
6. Service will auto-redeploy (takes 1-2 minutes)

**Wait for all 4 services to finish redeploying** before testing.

---

## Step 5: Test the Custom Domain

### Test the Frontend
1. Visit: https://chat.nagilla.me
2. Should load ChatEngine interface
3. Try guest mode
4. Try logging in with demo account

### Test API Connectivity
1. Open browser DevTools (F12)
2. Go to **Console** tab
3. Send a message in ChatEngine
4. Check for CORS errors (there should be none)

### Expected Result
✅ Chat interface loads
✅ Guest mode works
✅ Login/register works
✅ Messages send and receive
✅ No CORS errors
✅ WebSocket connects successfully

---

## Step 6: Add Link to Your Portfolio

Once everything is working, add ChatEngine to your portfolio.

### Update nagilla.me HTML

Add this link to your portfolio page:

```html
<!-- Simple Link -->
<a
  href="https://chat.nagilla.me"
  target="_blank"
  rel="noopener noreferrer"
  class="project-link"
>
  ChatEngine - Multi-Model AI Chat
</a>

<!-- Or as a Project Card -->
<div class="project-card">
  <h3>ChatEngine</h3>
  <p>Advanced AI chat platform with multi-model evaluation</p>
  <div class="tech-stack">
    <span>React</span>
    <span>FastAPI</span>
    <span>PostgreSQL</span>
    <span>Groq AI</span>
  </div>
  <a
    href="https://chat.nagilla.me"
    target="_blank"
    rel="noopener noreferrer"
    class="btn-primary"
  >
    Try Live Demo →
  </a>
  <a
    href="https://github.com/pnagilla/ChatEngine"
    target="_blank"
    rel="noopener noreferrer"
    class="btn-secondary"
  >
    View Code
  </a>
</div>
```

---

## Troubleshooting

### Issue: DNS not propagating after 1 hour
**Solution:**
```bash
# Clear local DNS cache (Mac)
sudo dscacheutil -flushcache; sudo killall -HUP mDNSResponder

# Clear local DNS cache (Windows)
ipconfig /flushdns

# Then check again
nslookup chat.nagilla.me
```

### Issue: Vercel shows "Invalid Configuration"
**Possible causes:**
1. DNS hasn't propagated yet (wait longer)
2. CNAME value is incorrect (must be exactly: `7d775b650390998a.vercel-dns-017.com`)
3. Typo in Host field (must be `chat`, not `chat.nagilla.me`)
4. Old DNS records cached (clear cache, wait 30 more minutes)

### Issue: CORS errors after DNS is working
**Solution:**
- Ensure you updated ALLOWED_ORIGINS in ALL 4 Render services
- Wait for all services to finish redeploying
- Try in incognito mode to avoid cached responses
- Check browser console for exact error message

### Issue: chat.nagilla.me shows SSL error
**Solution:**
- Vercel auto-provisions SSL certificates
- Can take 5-15 minutes after DNS verification
- If error persists after 1 hour, contact Vercel support

---

## Verification Checklist

Before considering setup complete:

- [ ] CNAME record added in Namecheap
- [ ] `nslookup chat.nagilla.me` returns correct CNAME
- [ ] Vercel shows "Valid Configuration"
- [ ] All 4 Render services updated with new ALLOWED_ORIGINS
- [ ] All services finished redeploying
- [ ] https://chat.nagilla.me loads successfully
- [ ] Can log in and send messages
- [ ] No CORS errors in browser console
- [ ] WebSocket connects (check Network tab)
- [ ] Link added to nagilla.me portfolio

---

## Summary

**You need to do:**
1. Add CNAME record in Namecheap (Host: `chat`, Value: `7d775b650390998a.vercel-dns-017.com`)
2. Wait 5-30 minutes for DNS to propagate
3. Update CORS in all 4 Render services (add chat.nagilla.me to ALLOWED_ORIGINS)
4. Test chat.nagilla.me
5. Add link to your portfolio

**DNS Record Details (copy this exactly):**
```
Type: CNAME
Host: chat
Value: 7d775b650390998a.vercel-dns-017.com
TTL: Automatic
```

---

## Need Help?

If you encounter issues:
1. Check which step is failing
2. Share screenshot of DNS records in Namecheap
3. Share screenshot of Vercel domain status
4. Share any error messages from browser console

Once DNS is propagated and Vercel shows "Valid Configuration", let me know and I'll help you update the CORS settings in Render!
