import React, { useEffect, useRef, useState } from 'react';
import { MessageBubble } from '../molecules/MessageBubble';
import { MessageInput } from '../molecules/MessageInput';
import { useChatStore } from '../../stores/chatStore';
import { useAuthStore } from '../../stores/authStore';
import { useUIStore } from '../../stores/uiStore';
import { wsClient } from '../../api/websocket';
import { apiClient } from '../../api/client';
import type { WebSocketMessage } from '../../types';

export const ChatInterface: React.FC = () => {
  const {
    messages,
    streamingMessage,
    isStreaming,
    currentConversation,
    addMessage,
    setMessages,
    setStreamingMessage,
    appendToStreamingMessage,
    clearStreamingMessage,
    setIsStreaming,
  } = useChatStore();
  const { isGuest } = useAuthStore();
  const { useDualModels } = useUIStore();
  const [hasAutoNamed, setHasAutoNamed] = useState(false);
  const [selectedModel, setSelectedModel] = useState<string>('auto');
  const [evaluationProgress, setEvaluationProgress] = useState<{
    total: number;
    completed: number;
    status: string;
  } | null>(null);

  const messagesEndRef = useRef<HTMLDivElement>(null);
  const streamingMessageRef = useRef('');
  const [modelSelectionInfo, setModelSelectionInfo] = useState<{
    selectedModel: string;
    score: number;
    reason: string;
    alternatives: Array<{
      model: string;
      model_name: string;
      content: string;
      score: number;
      reason: string;
    }>;
  } | null>(null);

  // Load messages when conversation changes
  useEffect(() => {
    const loadMessages = async () => {
      if (currentConversation?.id) {
        // Skip API call for guest users - messages are already loaded in ChatPage
        if (isGuest) {
          // Messages for guest users are already in the store from ChatPage
          return;
        }

        try {
          const conversationMessages = await apiClient.getMessages(currentConversation.id);
          setMessages(conversationMessages);
        } catch (error) {
          console.error('Failed to load messages:', error);
          setMessages([]);
        }
      } else {
        setMessages([]);
      }
    };

    loadMessages();
  }, [currentConversation?.id, isGuest, setMessages]);

  // Auto-scroll to bottom (use 'auto' for instant scroll to prevent shaking)
  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'auto' });
  };

  useEffect(() => {
    scrollToBottom();
  }, [messages, streamingMessage]);

  // Set up WebSocket message handler
  useEffect(() => {
    const unsubscribe = wsClient.onMessage(async (message: WebSocketMessage) => {
      if (message.type === 'evaluation_progress') {
        // Update progress indicator
        setEvaluationProgress({
          total: message.total_models,
          completed: message.completed_models,
          status: message.status
        });
      } else if (message.type === 'model_selection') {
        // Store model selection info to display with the response
        setModelSelectionInfo({
          selectedModel: message.selected_model,
          score: message.score,
          reason: message.reason,
          alternatives: message.alternatives || []
        });
        // Clear progress indicator
        setEvaluationProgress(null);
      } else if (message.type === 'token') {
        const messageId = message.message_id || '';

        if (message.done) {
          // Streaming finished - save the message
          if (streamingMessageRef.current && messageId) {
            const assistantMessage = {
              id: messageId,
              conversation_id: currentConversation?.id || '',
              role: 'assistant' as const,
              content: streamingMessageRef.current,
              model_used: message.model_used,
              attachments: [],
              metadata: {},
              created_at: new Date().toISOString(),
            };

            addMessage(assistantMessage);

            // Save to guest storage if in guest mode
            if (isGuest && currentConversation?.id) {
              const { GuestStorageManager } = await import('../../utils/guestStorage');
              GuestStorageManager.addMessage(currentConversation.id, assistantMessage);
            }
          }
          clearStreamingMessage();
          setIsStreaming(false);
          streamingMessageRef.current = '';
          // Keep model selection info visible - don't clear it
        } else {
          // Append token to streaming message
          // In intelligent selection mode, we only stream the winning response
          appendToStreamingMessage(message.content);
          streamingMessageRef.current += message.content;
        }
      } else if (message.type === 'error') {
        console.error('WebSocket error:', message);
        setIsStreaming(false);
        clearStreamingMessage();
        streamingMessageRef.current = '';

        // Show user-friendly error messages
        const { error, message: errorMessage } = message;
        if (error === 'rate_limit_exceeded') {
          const { default: toast } = await import('react-hot-toast');
          toast.error('Rate limit exceeded. Please wait a moment before sending another message.', {
            duration: 5000,
            icon: '⏱️',
          });
        } else if (errorMessage) {
          const { default: toast } = await import('react-hot-toast');
          toast.error(errorMessage, { duration: 4000 });
        }
      }
    });

    return () => {
      unsubscribe();
    };
  }, [currentConversation, isGuest, useDualModels, addMessage, appendToStreamingMessage, clearStreamingMessage, setIsStreaming]);

  const handleSendMessage = async (content: string, userSelectedModel?: string) => {
    if (!currentConversation) {
      console.error('Cannot send message: no conversation');
      return;
    }

    // Both guest and authenticated users use WebSocket for real AI responses
    if (!wsClient.isConnected()) {
      console.error('Cannot send message: WebSocket not connected');
      return;
    }

    // Add user message
    const userMessage = {
      id: crypto.randomUUID(),
      conversation_id: currentConversation.id,
      role: 'user' as const,
      content,
      attachments: [],
      metadata: {},
      created_at: new Date().toISOString(),
    };
    addMessage(userMessage);

    // Save to guest storage if in guest mode
    if (isGuest) {
      const { GuestStorageManager } = await import('../../utils/guestStorage');
      GuestStorageManager.addMessage(currentConversation.id, userMessage);
    }

    // Auto-generate title from first message
    if (!hasAutoNamed && currentConversation.title === 'New Conversation' && messages.length === 0) {
      const autoTitle = content.length > 50 ? content.substring(0, 50) + '...' : content;
      try {
        if (isGuest) {
          // Update guest conversation in sessionStorage
          const { GuestStorageManager } = await import('../../utils/guestStorage');
          GuestStorageManager.updateConversation(currentConversation.id, { title: autoTitle });
          useChatStore.getState().updateCurrentConversation({ title: autoTitle });
        } else {
          // Update authenticated conversation in database
          await apiClient.updateConversation(currentConversation.id, { title: autoTitle });
          useChatStore.getState().updateCurrentConversation({ title: autoTitle });
        }
        setHasAutoNamed(true);
      } catch (error) {
        console.error('Failed to auto-name conversation:', error);
      }
    }

    // Send via WebSocket with selected model (same for both guest and authenticated)
    // If user manually selected a model, don't use dual models - just use that one model
    const shouldUseDualModels = userSelectedModel ? false : useDualModels;
    console.log('[ChatInterface] Sending message:', { userSelectedModel, shouldUseDualModels, useDualModels });
    wsClient.sendChatMessage(currentConversation.id, content, userSelectedModel, shouldUseDualModels);
    setIsStreaming(true);
    setStreamingMessage('');
    streamingMessageRef.current = '';
    // Clear previous model selection info when sending new message
    setModelSelectionInfo(null);
  };

  const handleStopGeneration = () => {
    wsClient.stopGeneration();
    setIsStreaming(false);
    clearStreamingMessage();
    streamingMessageRef.current = '';
  };

  // Show welcome message if no conversation selected
  if (!currentConversation) {
    return (
      <div className="flex flex-col h-full items-center justify-center px-4">
        <div className="text-center max-w-2xl">
          <h2 className="text-3xl font-bold text-gray-900 dark:text-white mb-4">
            Welcome to Chat Engine
          </h2>
          <p className="text-gray-600 dark:text-gray-400 mb-6">
            Create a new conversation or select an existing one to start chatting with our AI models.
          </p>
          <div className="text-sm text-gray-500 dark:text-gray-500">
            <p>💡 Tip: Use the "+ New Conversation" button in the sidebar to get started</p>
          </div>
        </div>
      </div>
    );
  }

  return (
    <div className="flex flex-col h-full">
      {/* Messages Area */}
      <div className="flex-1 overflow-y-auto px-4 py-6">
        <div className="max-w-4xl mx-auto">
          {messages.length === 0 && (
            <div className="text-center text-gray-500 dark:text-gray-400 mt-8">
              <p>No messages yet. Start the conversation below!</p>
            </div>
          )}

          {messages.map((message, index) => {
            // Show model selection info on the last assistant message
            const isLastAssistantMessage =
              message.role === 'assistant' &&
              index === messages.length - 1 &&
              modelSelectionInfo;

            return (
              <MessageBubble
                key={message.id}
                message={message}
                modelSelectionInfo={isLastAssistantMessage ? modelSelectionInfo : null}
              />
            );
          })}

          {/* Evaluation Progress Indicator */}
          {evaluationProgress && (
            <div className="flex justify-start mb-4">
              <div className="max-w-[80%] rounded-lg px-4 py-3 bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800">
                <div className="flex items-center space-x-3">
                  <div className="flex space-x-1">
                    <span className="w-2 h-2 bg-blue-500 rounded-full animate-bounce" />
                    <span className="w-2 h-2 bg-blue-500 rounded-full animate-bounce delay-100" />
                    <span className="w-2 h-2 bg-blue-500 rounded-full animate-bounce delay-200" />
                  </div>
                  <div>
                    <p className="text-sm font-medium text-blue-900 dark:text-blue-100">
                      Evaluating {evaluationProgress.completed}/{evaluationProgress.total} models
                    </p>
                    <p className="text-xs text-blue-700 dark:text-blue-300">
                      Finding the best response for you...
                    </p>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* Streaming Message */}
          {isStreaming && (
            <MessageBubble
              message={{
                id: 'streaming',
                conversation_id: currentConversation?.id || '',
                role: 'assistant',
                content: streamingMessage || '',
                attachments: [],
                metadata: {},
                created_at: new Date().toISOString(),
              }}
              isStreaming={true}
            />
          )}

          <div ref={messagesEndRef} />
        </div>
      </div>

      {/* Input Area */}
      <MessageInput
        onSend={handleSendMessage}
        onStop={handleStopGeneration}
        isStreaming={isStreaming}
        disabled={!currentConversation}
        selectedModel={selectedModel}
        onModelChange={setSelectedModel}
      />
    </div>
  );
};
