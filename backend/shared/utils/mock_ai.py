"""
Mock AI Response Generator - For testing without real AI models.
Provides realistic-looking responses instantly without any API calls or downloads.
"""
import random
from typing import List, Dict, AsyncGenerator
import asyncio


class MockAI:
    """Generate mock AI responses for testing."""

    GREETINGS = [
        "Hello! I'm a mock AI assistant here to help you test the ChatEngine interface. How can I assist you today?",
        "Hi there! I'm currently running in demo mode. What would you like to talk about?",
        "Greetings! I'm a simulated AI assistant. Feel free to ask me anything while testing the system!",
    ]

    RESPONSES = [
        "That's an interesting question! In demo mode, I can help you test the chat interface and conversation flow.",
        "I understand what you're asking. This is a mock response to help you verify the system is working correctly.",
        "Thanks for your message! As a demo AI, I'm here to show you how the chat system responds to your inputs.",
        "Great question! While I'm just a mock assistant, I can help you test features like conversation history and message persistence.",
        "I appreciate your input! This response demonstrates how the AI integration works in the ChatEngine system.",
    ]

    CODE_RESPONSES = [
        "Here's a simple example in Python:\n\n```python\ndef hello_world():\n    print('Hello from ChatEngine!')\n    return 'Demo mode active'\n```\n\nThis is a mock code response to test syntax highlighting.",
        "I can help with that! Here's a mock JavaScript example:\n\n```javascript\nconst demoFunction = () => {\n  console.log('ChatEngine Demo');\n  return 'Testing complete';\n};\n```",
    ]

    LONG_RESPONSES = [
        """I'd be happy to provide a detailed response! Here's what I can tell you:

1. **ChatEngine Features**: The system supports real-time chat, conversation management, and multi-model AI selection.

2. **User Authentication**: You can use demo login, regular authentication, or guest mode for testing.

3. **Conversation Persistence**: Messages are saved automatically for authenticated users.

4. **Mock AI Mode**: Currently running in demo mode - perfect for testing the UI without API keys!

Feel free to ask more questions or test different features of the system.""",

        """Let me break this down for you:

**How ChatEngine Works:**
- Frontend built with React and TypeScript
- Backend uses FastAPI microservices
- Real-time communication via WebSocket
- PostgreSQL for data persistence
- Redis for caching and sessions

**Current Mode:**
You're chatting with a mock AI assistant, which means:
- No API keys required
- Instant responses
- Perfect for testing and development
- Can be replaced with real AI anytime

Is there anything specific you'd like to test?"""
    ]

    QUESTIONS = [
        "That's a great point! Can you tell me more about what you're trying to accomplish?",
        "Interesting! Would you like me to elaborate on any specific aspect?",
        "I see what you mean. What's the most important part for you?",
    ]

    @classmethod
    def detect_message_type(cls, message: str) -> str:
        """Detect the type of message to generate appropriate response."""
        msg_lower = message.lower()

        if any(word in msg_lower for word in ['hello', 'hi', 'hey', 'greetings']):
            return 'greeting'
        elif any(word in msg_lower for word in ['code', 'function', 'python', 'javascript', 'example']):
            return 'code'
        elif len(message) > 100 or '?' in message:
            return 'long'
        elif '?' in message:
            return 'question'
        else:
            return 'normal'

    @classmethod
    def generate_response(cls, user_message: str, conversation_history: List[Dict] = None) -> str:
        """
        Generate a mock AI response based on user message.

        Args:
            user_message: The user's message
            conversation_history: Previous messages in conversation

        Returns:
            str: Mock AI response
        """
        message_type = cls.detect_message_type(user_message)

        if message_type == 'greeting':
            return random.choice(cls.GREETINGS)
        elif message_type == 'code':
            return random.choice(cls.CODE_RESPONSES)
        elif message_type == 'long':
            return random.choice(cls.LONG_RESPONSES)
        elif message_type == 'question':
            return random.choice(cls.QUESTIONS)
        else:
            return random.choice(cls.RESPONSES)

    @classmethod
    async def generate_streaming_response(
        cls,
        user_message: str,
        conversation_history: List[Dict] = None
    ) -> AsyncGenerator[str, None]:
        """
        Generate a streaming mock AI response (simulates token-by-token generation).

        Args:
            user_message: The user's message
            conversation_history: Previous messages in conversation

        Yields:
            str: Individual tokens/words
        """
        # Get full response
        full_response = cls.generate_response(user_message, conversation_history)

        # Split into words and yield one at a time with small delay
        words = full_response.split()
        for i, word in enumerate(words):
            # Add space between words, except first word
            if i > 0:
                yield " "

            # Yield word character by character for realistic streaming
            for char in word:
                yield char
                # Small delay to simulate real AI generation
                await asyncio.sleep(0.02)  # 20ms per character

    @classmethod
    async def generate_streaming_tokens(
        cls,
        user_message: str,
        conversation_history: List[Dict] = None
    ) -> AsyncGenerator[Dict, None]:
        """
        Generate streaming tokens in Ollama API format.

        Args:
            user_message: The user's message
            conversation_history: Previous messages in conversation

        Yields:
            Dict: Token data in Ollama format
        """
        full_response = cls.generate_response(user_message, conversation_history)
        words = full_response.split()

        for i, word in enumerate(words):
            # Add space between words
            content = (" " if i > 0 else "") + word

            # Yield in Ollama chat format
            yield {
                "message": {
                    "role": "assistant",
                    "content": content
                },
                "done": False
            }

            # Small delay between words
            await asyncio.sleep(0.05)

        # Send final "done" message
        yield {
            "message": {
                "role": "assistant",
                "content": ""
            },
            "done": True
        }


# Create singleton instance
mock_ai = MockAI()
