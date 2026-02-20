#!/bin/bash

echo "🔍 Detailed CORS Debugging for chat.nagilla.me"
echo "================================================"
echo ""

# Test 1: Check if services are alive
echo "1️⃣  Checking if all services are running..."
echo ""

echo "   Testing API Gateway..."
API_RESPONSE=$(curl -s -w "\n%{http_code}" https://chatengine-api-gateway.onrender.com/api/v1/health 2>&1)
API_CODE=$(echo "$API_RESPONSE" | tail -1)
if [[ "$API_CODE" == "200" ]]; then
  echo "   ✅ API Gateway: UP (HTTP $API_CODE)"
else
  echo "   ❌ API Gateway: DOWN or ERROR (HTTP $API_CODE)"
fi

echo ""
echo "   Testing User Service..."
USER_RESPONSE=$(curl -s -w "\n%{http_code}" https://chatengine-user-service.onrender.com/health 2>&1)
USER_CODE=$(echo "$USER_RESPONSE" | tail -1)
if [[ "$USER_CODE" == "200" ]]; then
  echo "   ✅ User Service: UP (HTTP $USER_CODE)"
else
  echo "   ❌ User Service: DOWN or ERROR (HTTP $USER_CODE)"
fi

echo ""
echo "================================================"
echo ""

# Test 2: Full CORS preflight check
echo "2️⃣  Testing CORS Preflight (OPTIONS request)..."
echo ""

echo "   Origin: https://chat.nagilla.me"
echo "   Method: POST"
echo "   Endpoint: /api/v1/auth/login"
echo ""

CORS_RESPONSE=$(curl -s -X OPTIONS \
  https://chatengine-api-gateway.onrender.com/api/v1/auth/login \
  -H "Origin: https://chat.nagilla.me" \
  -H "Access-Control-Request-Method: POST" \
  -H "Access-Control-Request-Headers: Content-Type" \
  -v 2>&1)

echo "   Response Headers:"
echo "$CORS_RESPONSE" | grep -i "< access-control" | sed 's/^/   /'

echo ""

# Check for the critical header
if echo "$CORS_RESPONSE" | grep -qi "access-control-allow-origin.*chat.nagilla.me"; then
  echo "   ✅ CORS Allow-Origin: FOUND (chat.nagilla.me is allowed)"
elif echo "$CORS_RESPONSE" | grep -qi "access-control-allow-origin"; then
  ALLOWED=$(echo "$CORS_RESPONSE" | grep -i "access-control-allow-origin" | sed 's/.*: //')
  echo "   ⚠️  CORS Allow-Origin: FOUND but wrong origin"
  echo "   Expected: https://chat.nagilla.me"
  echo "   Got: $ALLOWED"
else
  echo "   ❌ CORS Allow-Origin: NOT FOUND"
  echo "   This means the backend rejected the origin."
fi

echo ""
echo "================================================"
echo ""

# Test 3: Test actual POST request
echo "3️⃣  Testing Actual Login Request..."
echo ""

LOGIN_RESPONSE=$(curl -s -X POST \
  https://chatengine-api-gateway.onrender.com/api/v1/auth/login \
  -H "Origin: https://chat.nagilla.me" \
  -H "Content-Type: application/json" \
  -d '{"email":"test@example.com","password":"test"}' \
  -w "\nHTTP_CODE:%{http_code}" \
  -v 2>&1)

HTTP_CODE=$(echo "$LOGIN_RESPONSE" | grep "HTTP_CODE:" | cut -d':' -f2)
echo "   HTTP Status Code: $HTTP_CODE"

if echo "$LOGIN_RESPONSE" | grep -qi "access-control-allow-origin.*chat.nagilla.me"; then
  echo "   ✅ CORS header present in response"
else
  echo "   ❌ CORS header missing in response"
fi

echo ""
echo "================================================"
echo ""

# Test 4: Check what origins ARE allowed
echo "4️⃣  Checking What Origins Are Currently Allowed..."
echo ""

echo "   Testing localhost:5173 (should work)..."
LOCAL_TEST=$(curl -s -X OPTIONS \
  https://chatengine-api-gateway.onrender.com/api/v1/auth/login \
  -H "Origin: http://localhost:5173" \
  -H "Access-Control-Request-Method: POST" \
  -I 2>&1 | grep -i "access-control-allow-origin")

if [[ -n "$LOCAL_TEST" ]]; then
  echo "   ✅ localhost:5173 is allowed"
  echo "   $LOCAL_TEST"
else
  echo "   ❌ localhost:5173 is NOT allowed"
fi

echo ""
echo "   Testing Vercel URL (should work)..."
VERCEL_TEST=$(curl -s -X OPTIONS \
  https://chatengine-api-gateway.onrender.com/api/v1/auth/login \
  -H "Origin: https://chat-engine-git-main-pranaya-reddys-projects.vercel.app" \
  -H "Access-Control-Request-Method: POST" \
  -I 2>&1 | grep -i "access-control-allow-origin")

if [[ -n "$VERCEL_TEST" ]]; then
  echo "   ✅ Vercel URL is allowed"
  echo "   $VERCEL_TEST"
else
  echo "   ❌ Vercel URL is NOT allowed"
fi

echo ""
echo "================================================"
echo ""

# Summary
echo "📊 Summary & Recommendations"
echo ""

if echo "$CORS_RESPONSE" | grep -qi "access-control-allow-origin.*chat.nagilla.me"; then
  echo "✅ CORS is configured correctly!"
  echo ""
  echo "If login still fails:"
  echo "  1. Clear browser cache (Ctrl+Shift+Delete)"
  echo "  2. Try in incognito/private window"
  echo "  3. Check browser console (F12) for other errors"
else
  echo "❌ CORS is NOT configured correctly"
  echo ""
  echo "Possible causes:"
  echo "  1. Services haven't finished redeploying"
  echo "     → Check Render dashboard for deployment status"
  echo ""
  echo "  2. ALLOWED_ORIGINS has typo or wrong format"
  echo "     → Should be: https://chat-engine-git-main-pranaya-reddys-projects.vercel.app,https://chat.nagilla.me,https://nagilla.me"
  echo "     → NO spaces between URLs"
  echo "     → Include https:// prefix"
  echo ""
  echo "  3. Environment variable not set in ALL 4 services"
  echo "     → api-gateway"
  echo "     → websocket-service"
  echo "     → user-service"
  echo "     → conversation-service"
  echo ""
  echo "Next steps:"
  echo "  1. Go to Render Dashboard"
  echo "  2. Check each service → Logs"
  echo "  3. Look for: 'Using ALLOWED_ORIGINS from environment:'"
  echo "  4. Should show: https://chat.nagilla.me in the list"
  echo "  5. If not showing, manually redeploy the service"
fi

echo ""
