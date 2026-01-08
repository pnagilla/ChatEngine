import { useEffect } from 'react';
import { useParams } from 'react-router-dom';
import { Sidebar } from '../organisms/Sidebar';
import { ChatInterface } from '../organisms/ChatInterface';
import { useChatStore } from '../../stores/chatStore';
import { useAuthStore } from '../../stores/authStore';
import { apiClient } from '../../api/client';
import { wsClient } from '../../api/websocket';
import { GuestStorageManager } from '../../utils/guestStorage';
import toast from 'react-hot-toast';

export const ChatPage: React.FC = () => {
  const { conversationId } = useParams<{ conversationId?: string }>();
  const { setConversations, setCurrentConversation, setMessages, clearAll } = useChatStore();
  const { isAuthenticated, isGuest, setGuestMode } = useAuthStore();

  // Automatically enable guest mode for unauthenticated users
  useEffect(() => {
    if (!isAuthenticated && !isGuest) {
      setGuestMode(true);
    }
  }, [isAuthenticated, isGuest, setGuestMode]);

  useEffect(() => {
    // For authenticated users, load conversations from backend
    if (isAuthenticated && !isGuest) {
      // Clear any guest data when switching to authenticated mode
      GuestStorageManager.clearAll();

      // Clear the Zustand store state completely before loading authenticated data
      clearAll();

      const loadConversations = async () => {
        try {
          const conversations = await apiClient.getConversations();
          setConversations(conversations);

          // If conversationId is in URL, load that specific conversation and its messages
          if (conversationId) {
            const conversation = await apiClient.getConversation(conversationId);
            setCurrentConversation(conversation);

            // Load messages for this conversation
            const messages = await apiClient.getMessages(conversationId);
            setMessages(messages);
          }
        } catch (error: any) {
          console.error('Failed to load conversations:', error);
          const errorMessage = error?.response?.data?.detail || error.message || 'Failed to load conversations';
          toast.error(errorMessage);
        }
      };

      loadConversations();

      // Connect WebSocket for authenticated users
      if (!wsClient.isConnected()) {
        wsClient.connect().catch((error) => {
          console.error('WebSocket connection failed:', error);
          toast.error('Failed to connect to chat service. Real-time features may not work.');
        });
      }
    } else if (isGuest) {
      // For guest users, load from sessionStorage
      // Clear all Zustand store state completely before loading guest data
      clearAll();

      // Load guest conversations from sessionStorage
      const guestConversations = GuestStorageManager.getConversations();
      setConversations(guestConversations);

      // If conversationId is in URL, load that specific guest conversation
      if (conversationId) {
        const conversation = GuestStorageManager.getConversation(conversationId);
        if (conversation) {
          setCurrentConversation(conversation);
          const messages = GuestStorageManager.getMessages(conversationId);
          setMessages(messages);
        }
      } else {
        // Load the most recent conversation or current one
        const currentConv = GuestStorageManager.getCurrentConversation();
        if (currentConv) {
          setCurrentConversation(currentConv);
          const messages = GuestStorageManager.getMessages(currentConv.id);
          setMessages(messages);
        }
      }

      // Connect WebSocket for guest users too
      if (!wsClient.isConnected()) {
        wsClient.connect().catch((error) => {
          console.error('WebSocket connection failed:', error);
          toast.error('Failed to connect to chat service. Real-time features may not work.');
        });
      }
    }

    return () => {
      // Cleanup if needed - but don't disconnect WebSocket as it might be used in other tabs
    };
  }, [isAuthenticated, isGuest, conversationId, setConversations, setCurrentConversation, setMessages, clearAll]);

  return (
    <div className="h-screen flex overflow-hidden bg-white dark:bg-gray-900">
      <Sidebar />
      <main className="flex-1 flex flex-col overflow-hidden">
        <ChatInterface />
      </main>
    </div>
  );
};
