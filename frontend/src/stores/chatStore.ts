import { create } from 'zustand';
import type { Conversation, Message } from '../types';

interface StreamingMessage {
  id: string;
  content: string;
  model: string;
}

interface ChatState {
  conversations: Conversation[];
  currentConversation: Conversation | null;
  messages: Message[];
  streamingMessage: string;
  streamingMessages: StreamingMessage[]; // For dual model responses
  isStreaming: boolean;

  setConversations: (conversations: Conversation[]) => void;
  setCurrentConversation: (conversation: Conversation | null) => void;
  updateCurrentConversation: (updates: Partial<Conversation>) => void;
  setMessages: (messages: Message[]) => void;
  addMessage: (message: Message) => void;
  updateMessage: (id: string, updates: Partial<Message>) => void;
  setStreamingMessage: (content: string) => void;
  appendToStreamingMessage: (content: string) => void;
  addStreamingMessage: (id: string, model: string) => void;
  appendToStreamingMessageById: (id: string, content: string) => void;
  clearStreamingMessage: () => void;
  clearStreamingMessages: () => void;
  setIsStreaming: (isStreaming: boolean) => void;
  clearAll: () => void;
}

export const useChatStore = create<ChatState>((set) => ({
  conversations: [],
  currentConversation: null,
  messages: [],
  streamingMessage: '',
  streamingMessages: [],
  isStreaming: false,

  setConversations: (conversations) => set({ conversations }),

  setCurrentConversation: (conversation) => set({ currentConversation: conversation }),

  updateCurrentConversation: (updates) =>
    set((state) => ({
      currentConversation: state.currentConversation
        ? { ...state.currentConversation, ...updates }
        : null,
      conversations: state.conversations.map((conv) =>
        conv.id === state.currentConversation?.id
          ? { ...conv, ...updates }
          : conv
      ),
    })),

  setMessages: (messages) => set({ messages }),

  addMessage: (message) =>
    set((state) => ({
      messages: [...state.messages, message],
    })),

  updateMessage: (id, updates) =>
    set((state) => ({
      messages: state.messages.map((msg) =>
        msg.id === id ? { ...msg, ...updates } : msg
      ),
    })),

  setStreamingMessage: (content) => set({ streamingMessage: content }),

  appendToStreamingMessage: (content) =>
    set((state) => ({
      streamingMessage: state.streamingMessage + content,
    })),

  addStreamingMessage: (id, model) =>
    set((state) => ({
      streamingMessages: [...state.streamingMessages, { id, content: '', model }],
    })),

  appendToStreamingMessageById: (id, content) =>
    set((state) => ({
      streamingMessages: state.streamingMessages.map((msg) =>
        msg.id === id ? { ...msg, content: msg.content + content } : msg
      ),
    })),

  clearStreamingMessage: () => set({ streamingMessage: '' }),

  clearStreamingMessages: () => set({ streamingMessages: [] }),

  setIsStreaming: (isStreaming) => set({ isStreaming }),

  // Clear all chat data (useful when switching between guest/authenticated modes)
  clearAll: () => set({
    conversations: [],
    currentConversation: null,
    messages: [],
    streamingMessage: '',
    streamingMessages: [],
    isStreaming: false,
  }),
}));
