#!/bin/bash
# Wake up all Render services

echo "🚀 Waking up ChatEngine services..."

echo "1. Waking API Gateway..."
curl -s https://chatengine-api-gateway.onrender.com/api/v1/health > /dev/null
echo "   ✓ API Gateway pinged"

echo "2. Waking WebSocket service..."
curl -s https://chatengine-websocket.onrender.com/health > /dev/null
echo "   ✓ WebSocket pinged"

echo "3. Waking User service..."
curl -s https://chatengine-user-service.onrender.com/health > /dev/null
echo "   ✓ User service pinged"

echo "4. Waking Conversation service..."
curl -s https://chatengine-conversation-service.onrender.com/health > /dev/null
echo "   ✓ Conversation service pinged"

echo ""
echo "✅ All services pinged! Wait 30-60 seconds, then try your app."
echo ""
