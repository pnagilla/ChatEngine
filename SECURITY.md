# Security Guide

## API Key Safety

### ⚠️ IMPORTANT: Never Commit API Keys to Git!

API keys are secrets that give access to paid services. If exposed publicly, they can be:
- Used by others (costing you money)
- Automatically revoked by the provider
- Exploited for malicious purposes

### How to Keep Your API Keys Safe

#### 1. Use Environment Variables

Store sensitive data in `.env` file:
```bash
GROQ_API_KEY=your-actual-key-here
```

#### 2. Add .env to .gitignore

Your `.gitignore` file should include:
```
.env
.env.local
.env.*.local
*.key
*.pem
secrets/
```

#### 3. Use .env.template Instead

Create a template file (`.env.template`) with placeholder values:
```bash
GROQ_API_KEY=your-groq-api-key-here
```

Commit the template, NOT the actual `.env` file!

#### 4. Check Before Committing

Before `git push`, always run:
```bash
# Check what's being committed
git status

# Make sure .env is NOT listed
git diff --cached

# Verify .env is ignored
git check-ignore .env
```

### What to Do If You Accidentally Exposed an API Key

If you accidentally committed an API key:

1. **Immediately revoke the key**
   - Go to the provider's dashboard
   - Delete/revoke the exposed key
   - Generate a new key

2. **Remove from Git history**
   ```bash
   # Remove file from Git tracking
   git rm --cached .env

   # Commit the removal
   git commit -m "Remove .env from tracking"

   # Push to remote
   git push
   ```

3. **Update your local .env**
   - Replace old key with new key
   - Never commit again!

4. **Optional: Clean Git history completely**
   ```bash
   # Use git-filter-repo to remove sensitive data
   git filter-repo --invert-paths --path .env

   # Force push (warning: destructive!)
   git push origin --force --all
   ```

### Getting Your Groq API Key

1. Go to https://console.groq.com/
2. Sign up (free account)
3. Navigate to "API Keys" section
4. Click "Create API Key"
5. Copy the key (you'll only see it once!)
6. Paste it in your local `.env` file
7. **Never share or commit this key!**

### Environment Variables for Different Environments

**Development (.env)**:
```bash
GROQ_API_KEY=your-dev-key
DATABASE_URL=postgresql://localhost:5432/chatengine
```

**Production (Server environment variables)**:
Set these in your hosting platform (Render, Heroku, etc.):
- Use their web dashboard to set environment variables
- Never hardcode in code
- Never commit to Git

### GitHub Security Features

GitHub will automatically scan for exposed secrets and alert you. If you receive an alert:

1. **Act immediately** - the key is compromised
2. **Revoke the key** at the provider
3. **Generate a new key**
4. **Remove from Git history**
5. **Update your local .env**

### Best Practices Summary

✅ **DO**:
- Use `.env` file for local development
- Add `.env` to `.gitignore`
- Commit `.env.template` or `.env.example`
- Use environment variables in production
- Rotate keys regularly
- Use different keys for dev/staging/production

❌ **DON'T**:
- Commit `.env` file to Git
- Hardcode API keys in code
- Share keys in chat/email
- Use production keys in development
- Store keys in code comments
- Screenshot keys and share

### Additional Security Measures

1. **Use a secrets manager** (for production):
   - AWS Secrets Manager
   - HashiCorp Vault
   - Google Secret Manager

2. **Enable 2FA** on all service accounts

3. **Monitor API usage**:
   - Check Groq dashboard regularly
   - Set up usage alerts
   - Review API logs

4. **Implement rate limiting** in your app

5. **Use API key rotation** (change keys periodically)

### Contact

If you discover a security vulnerability in this project:
- Email: [your-email@example.com]
- Do NOT create a public GitHub issue
- Allow time for a fix before public disclosure

---

**Remember**: Security is everyone's responsibility. When in doubt, ask!
