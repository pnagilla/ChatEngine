#!/bin/bash

echo "🧪 Testing CORS configuration for chat.nagilla.me..."
echo ""

echo "1️⃣  Testing API Gateway CORS..."
RESULT=$(curl -s -X OPTIONS https://chatengine-api-gateway.onrender.com/api/v1/auth/login \
  -H "Origin: https://chat.nagilla.me" \
  -H "Access-Control-Request-Method: POST" \
  -I 2>&1 | grep -i "access-control-allow-origin")

if [[ "$RESULT" == *"chat.nagilla.me"* ]]; then
  echo "   ✅ API Gateway CORS: OK"
else
  echo "   ❌ API Gateway CORS: FAILED"
  echo "   Expected: access-control-allow-origin: https://chat.nagilla.me"
  echo "   Got: $RESULT"
fi

echo ""
echo "2️⃣  Testing User Service health..."
HEALTH=$(curl -s https://chatengine-user-service.onrender.com/health)
if [[ "$HEALTH" == *"healthy"* ]] || [[ "$HEALTH" == *"ok"* ]]; then
  echo "   ✅ User Service: OK"
else
  echo "   ⚠️  User Service: Not responding (might be sleeping)"
fi

echo ""
echo "3️⃣  Testing WebSocket service..."
WS_HEALTH=$(curl -s https://chatengine-websocket.onrender.com/health)
if [[ "$WS_HEALTH" == *"healthy"* ]] || [[ "$WS_HEALTH" == *"ok"* ]]; then
  echo "   ✅ WebSocket Service: OK"
else
  echo "   ⚠️  WebSocket Service: Not responding (might be sleeping)"
fi

echo ""
echo "4️⃣  Testing Conversation Service health..."
CONV_HEALTH=$(curl -s https://chatengine-conversation-service.onrender.com/health)
if [[ "$CONV_HEALTH" == *"healthy"* ]] || [[ "$CONV_HEALTH" == *"ok"* ]]; then
  echo "   ✅ Conversation Service: OK"
else
  echo "   ⚠️  Conversation Service: Not responding (might be sleeping)"
fi

echo ""
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
if [[ "$RESULT" == *"chat.nagilla.me"* ]]; then
  echo "✅ CORS is configured correctly!"
  echo "   You should now be able to login at https://chat.nagilla.me"
else
  echo "❌ CORS is NOT configured correctly"
  echo "   Update ALLOWED_ORIGINS in all 4 Render services"
  echo "   See CORS_FIX_GUIDE.md for instructions"
fi
echo ""
