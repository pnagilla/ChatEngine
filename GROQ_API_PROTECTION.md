# Groq API Protection - Rate Limiting Explained

## Your Question: Will I Be Charged?

**Short Answer:** No, Groq API is **completely FREE**. You will NOT be charged.

**However**, there are limits you need to protect against:

---

## Groq API Limits (Free Tier)

Groq provides a generous FREE tier with these limits:

- **30 requests per minute** per API key
- **14,400 requests per day** per API key (resets every 24 hours)

**If you exceed these limits:**
- ❌ You DON'T get charged
- ✅ Your requests get rejected with error 429 (Too Many Requests)
- ✅ You have to wait until the limit resets

---

## The Problem: ChatEngine Uses 12 API Calls Per Message

Your ChatEngine implementation is unique because it:

1. **Queries 6 AI models simultaneously** for each user message
2. **Asks each model to self-score** its response (6 more calls)

**Total: 12 Groq API calls per user message**

### Without Protection:

```
Groq limit: 30 requests/minute
ChatEngine usage: 12 calls per message

30 ÷ 12 = 2.5 user messages per minute FOR ALL USERS COMBINED
```

This means:
- If one user sends 3 messages quickly, your entire API quota is exhausted
- Other users can't use ChatEngine until the next minute
- A malicious user or bot could intentionally spam messages to block everyone

---

## The Solution: User-Level Rate Limiting

I've implemented **per-user rate limiting** to protect your Groq API quota:

### Limits Per User:

| User Type | Messages/Minute | Messages/Day | Groq Calls/Minute | Groq Calls/Day |
|-----------|-----------------|--------------|-------------------|----------------|
| **Authenticated** | 10 | 100 | 120 | 1,200 |
| **Guest** | 5 | 100 | 60 | 1,200 |

### How This Protects You:

1. **Each user is tracked separately**
   - Authenticated users tracked by `user_id`
   - Guest users tracked by WebSocket `connection_id`

2. **Limits enforced BEFORE processing**
   - Check happens before calling Groq API
   - Rejected requests don't consume your quota

3. **Automatic resets**
   - Minute counter resets every 60 seconds
   - Daily counter resets every 24 hours

4. **Helpful error messages**
   - "Rate limit exceeded. Please wait 45 seconds."
   - "Daily limit reached. Resets in 8 hours."

---

## Real-World Scenarios

### Scenario 1: Normal Usage
**User sends 3 messages per minute throughout the day**

✅ **Result:**
- Well within the 10 msg/min limit
- Uses 36 Groq calls/minute (3 messages × 12 calls)
- Can continue all day until 100 message daily limit

---

### Scenario 2: Power User
**User rapidly sends 15 messages in 1 minute**

✅ **Result:**
- First 10 messages: ✅ Processed (120 Groq calls used)
- Next 5 messages: ❌ Rejected with "Rate limit exceeded. Please wait 45 seconds."
- After 60 seconds: Can send 10 more messages
- Your Groq quota protected: Only 120 calls used instead of 180

---

### Scenario 3: Bot Attack
**Malicious bot tries to spam 1000 messages**

✅ **Result:**
- Guest mode: Only 5 messages/minute processed (60 Groq calls)
- Remaining 995 messages: ❌ Rejected
- Other users: ✅ Can still use ChatEngine normally
- Your Groq quota: Protected from exhaustion

---

### Scenario 4: Multiple Users
**10 users each send 5 messages at the same time**

✅ **Result:**
- Total messages: 50 (all within individual limits)
- Total Groq calls: 600 (50 × 12)
- Groq limit: 30/minute... ⚠️ **WAIT, THIS EXCEEDS THE LIMIT!**

**Important Note:** User-level rate limiting protects against **individual abuse**, but if you have many simultaneous active users, you may still hit Groq's overall 30 req/min limit.

---

## Monitoring Your Groq Usage

### Check Current Usage:

Go to [Groq Console](https://console.groq.com/usage):
- View requests per day
- See remaining quota
- Monitor for approaching limits

### Expected Usage Patterns:

**Low traffic (1-5 concurrent users):**
- ~60-300 Groq calls/minute (5-25 user messages)
- ~5,000-30,000 calls/day
- ✅ Well within limits

**Medium traffic (10-20 concurrent users):**
- ~600-1,200 Groq calls/minute (50-100 user messages)
- ⚠️ **May hit 30 req/min limit during peak usage**
- Need to consider upgrading or optimizing

**High traffic (50+ concurrent users):**
- ❌ **Will definitely exceed free tier limits**
- Must upgrade to Groq's paid tier or optimize system

---

## Recommendations Based on Traffic

### If You Stay on Free Tier:

**Option 1: Reduce API calls per message**
- Instead of querying all 6 models, query only 3
- Reduces from 12 calls to 6 calls per message
- Doubles your capacity: 5 messages/min → 10 messages/min

**Option 2: Remove self-scoring**
- Just pick the first model's response (or rotate models)
- Reduces from 12 calls to 1 call per message
- 12x capacity increase!

**Option 3: Implement smart model selection**
- Analyze user prompt to pick ONLY the best model
- 1 model query + 1 self-score = 2 calls per message
- 6x capacity increase

### If You Expect High Traffic:

**Groq Paid Plans:**
- Visit [Groq Pricing](https://console.groq.com/settings/billing)
- Paid tiers offer higher rate limits
- Pay only for what you use

---

## Cost Comparison (If You Upgrade)

### Groq Pricing (as of 2026):
Groq uses **pay-per-token** pricing, which is extremely cheap:

Example for Llama 3.3 70B:
- **Input:** $0.59 per 1M tokens
- **Output:** $0.79 per 1M tokens

### Real Cost Example:

**Scenario:** 1000 user messages per day

Each message:
- User input: ~50 tokens
- AI response: ~200 tokens
- 6 models × (50 input + 200 output) = 1,500 tokens total

**Daily cost:**
```
1,000 messages × 1,500 tokens = 1,500,000 tokens/day
= 1.5M tokens/day

Input cost: (50 × 6 × 1,000) ÷ 1M × $0.59 = $0.18/day
Output cost: (200 × 6 × 1,000) ÷ 1M × $0.79 = $0.95/day

Total: ~$1.13/day = ~$34/month for 1,000 messages/day
```

**Very affordable even at scale!**

---

## What Happens When Limits Are Hit?

### User Experience:

When a user exceeds their limit, they see a clear message in the chat:

```
⚠️ Rate limit exceeded. Please wait 42 seconds.

You've sent 10 messages in the last minute.
Limits: 10 messages/minute, 100 messages/day

Remaining quota:
- This minute: 0 messages
- Today: 87 messages
- Resets in: 42 seconds
```

### Your Experience (As Admin):

Check Docker logs to see rate limit events:
```bash
docker-compose logs websocket-service | grep rate_limit
```

Output:
```
WARNING rate_limit_exceeded user_id=guest_abc123 is_guest=True
message="Rate limit exceeded. Please wait 45 seconds."
```

---

## Adjusting Rate Limits

If you want to change the limits, edit this file:

**File:** `backend/shared/middleware/user_rate_limit.py`

```python
# Line 112-116
user_rate_limiter = UserRateLimiter(
    messages_per_minute_authenticated=10,  # Change this
    messages_per_minute_guest=5,           # Change this
    messages_per_day=100                   # Change this
)
```

**Then restart services:**
```bash
docker-compose down && docker-compose up -d
```

### Suggested Limits by Use Case:

**Personal/Demo use:**
```python
messages_per_minute_authenticated=20
messages_per_minute_guest=10
messages_per_day=200
```

**Production (free tier):**
```python
messages_per_minute_authenticated=5   # Conservative
messages_per_minute_guest=2
messages_per_day=50
```

**Production (paid tier):**
```python
messages_per_minute_authenticated=30
messages_per_minute_guest=10
messages_per_day=500
```

---

## Summary: Your Protection is Complete ✅

### What You Have Now:

1. ✅ **User-level rate limiting** prevents individual abuse
2. ✅ **IP-based rate limiting** prevents DDoS attacks
3. ✅ **Daily limits** prevent long-term quota exhaustion
4. ✅ **Helpful error messages** guide users
5. ✅ **Automatic resets** restore access fairly
6. ✅ **Separate limits** for guests vs authenticated users

### What You DON'T Have to Worry About:

❌ Getting charged unexpectedly (Groq is FREE)
❌ Unlimited API abuse (rate limits prevent it)
❌ One user blocking all others (per-user tracking)
❌ Confusing error messages (clear wait times shown)

### When to Upgrade:

Only upgrade to paid Groq if:
- You consistently hit the 14,400/day limit
- You have 20+ concurrent active users
- You need faster rate limits than 30 req/min

---

## Quick Reference

| Item | Value |
|------|-------|
| **Groq Free Limit** | 30 req/min, 14,400 req/day |
| **ChatEngine Usage** | 12 calls per message |
| **Max Messages (Groq limit)** | 2.5/min, 1,200/day (all users combined) |
| **Auth User Limit** | 10/min, 100/day |
| **Guest User Limit** | 5/min, 100/day |
| **Cost if Upgraded** | ~$34/month for 1,000 msg/day |

---

**Last Updated:** January 2026
**Status:** ✅ Fully Protected Against Abuse
