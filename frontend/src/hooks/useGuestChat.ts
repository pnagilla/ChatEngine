import { useEffect } from 'react';
import { useChatStore } from '../stores/chatStore';
import { GuestStorageManager } from '../utils/guestStorage';
import type { Conversation, Message } from '../types';
import { v4 as uuidv4 } from 'uuid';

/**
 * Hook for managing guest chat functionality
 * Handles local-only conversations and messages stored in sessionStorage
 */
export const useGuestChat = () => {
  const {
    conversations,
    currentConversation,
    messages,
    setConversations,
    setCurrentConversation,
    setMessages,
    addMessage,
  } = useChatStore();

  // Load guest data from sessionStorage on mount
  useEffect(() => {
    const guestConversations = GuestStorageManager.getConversations();
    const guestCurrentConversation = GuestStorageManager.getCurrentConversation();

    if (guestConversations.length > 0) {
      setConversations(guestConversations);
    }

    if (guestCurrentConversation) {
      setCurrentConversation(guestCurrentConversation);
      const guestMessages = GuestStorageManager.getMessages(guestCurrentConversation.id);
      setMessages(guestMessages);
    }
  }, [setConversations, setCurrentConversation, setMessages]);

  // Sync conversations to sessionStorage whenever they change
  useEffect(() => {
    if (conversations.length > 0) {
      conversations.forEach((conv) => {
        GuestStorageManager.saveConversation(conv);
      });
    }
  }, [conversations]);

  // Sync current conversation to sessionStorage
  useEffect(() => {
    GuestStorageManager.setCurrentConversation(currentConversation);
  }, [currentConversation]);

  // Sync messages to sessionStorage
  useEffect(() => {
    if (currentConversation && messages.length > 0) {
      GuestStorageManager.saveMessages(currentConversation.id, messages);
    }
  }, [currentConversation, messages]);

  /**
   * Create a new guest conversation
   */
  const createGuestConversation = (title: string = 'New Conversation'): Conversation => {
    const newConversation: Conversation = {
      id: uuidv4(),
      user_id: 'guest',
      title,
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString(),
      is_archived: false,
      metadata: {},
      messages: [],
    };

    GuestStorageManager.saveConversation(newConversation);
    const updatedConversations = [newConversation, ...conversations];
    setConversations(updatedConversations);
    setCurrentConversation(newConversation);
    setMessages([]);

    return newConversation;
  };

  /**
   * Delete a guest conversation
   */
  const deleteGuestConversation = (id: string): void => {
    GuestStorageManager.deleteConversation(id);
    const updatedConversations = conversations.filter((c) => c.id !== id);
    setConversations(updatedConversations);

    // If deleted conversation was current, clear it
    if (currentConversation?.id === id) {
      setCurrentConversation(null);
      setMessages([]);
    }
  };

  /**
   * Update a guest conversation
   */
  const updateGuestConversation = (id: string, updates: Partial<Conversation>): void => {
    GuestStorageManager.updateConversation(id, updates);
    const updatedConversations = conversations.map((c) =>
      c.id === id ? { ...c, ...updates, updated_at: new Date().toISOString() } : c
    );
    setConversations(updatedConversations);

    // Update current conversation if it's the one being updated
    if (currentConversation?.id === id) {
      setCurrentConversation({ ...currentConversation, ...updates });
    }
  };

  /**
   * Send a message in guest mode
   * Uses Mock AI for instant demo responses (no backend required)
   */
  const sendGuestMessage = async (content: string): Promise<void> => {
    if (!currentConversation) {
      throw new Error('No active conversation');
    }

    // Add user message
    const userMessage: Message = {
      id: uuidv4(),
      conversation_id: currentConversation.id,
      role: 'user',
      content,
      created_at: new Date().toISOString(),
      metadata: {},
      attachments: [],
    };

    addMessage(userMessage);
    GuestStorageManager.addMessage(currentConversation.id, userMessage);

    // Auto-generate title from first message if it's "New Conversation"
    const existingMessages = GuestStorageManager.getMessages(currentConversation.id);
    if (existingMessages.length === 1 && currentConversation.title === 'New Conversation') {
      // Take first 50 chars of message as title
      const autoTitle = content.length > 50 ? content.substring(0, 50) + '...' : content;
      updateGuestConversation(currentConversation.id, { title: autoTitle });
    }

    // Generate mock AI response instantly
    try {
      // Simple mock AI response generator
      const mockResponses = [
        "That's an interesting question! I'm a mock AI assistant running in demo mode. This response demonstrates how the chat interface works.",
        "Thanks for your message! In guest mode, I provide instant demo responses so you can test the UI without needing API keys or downloading models.",
        "Great point! As a mock assistant, I help you explore ChatEngine's features. Feel free to try creating new conversations or testing the interface.",
        "I understand! This is a simulated response to show how AI chat works in ChatEngine. For real AI, you'll need to configure an API key.",
      ];

      const codeResponses = [
        "Here's a simple example:\n\n```python\ndef demo_function():\n    return 'This is mock code to demonstrate syntax highlighting!'\n```\n\nThis shows how code blocks render in the chat.",
      ];

      const greetings = [
        "Hello! I'm a demo AI assistant helping you test ChatEngine. How can I assist you today?",
        "Hi there! Welcome to guest mode. I'm here to show you how the chat interface works!",
      ];

      // Detect message type
      const isGreeting = /^(hi|hello|hey|greetings)/i.test(content);
      const isCode = /(code|function|python|javascript|example)/i.test(content);

      let responseContent: string;
      if (isGreeting) {
        responseContent = greetings[Math.floor(Math.random() * greetings.length)];
      } else if (isCode) {
        responseContent = codeResponses[0];
      } else {
        responseContent = mockResponses[Math.floor(Math.random() * mockResponses.length)];
      }

      // Simulate a small delay for realism
      await new Promise(resolve => setTimeout(resolve, 500));

      const assistantMessage: Message = {
        id: uuidv4(),
        conversation_id: currentConversation.id,
        role: 'assistant',
        content: responseContent,
        created_at: new Date().toISOString(),
        metadata: { mock_ai: true },
        model_used: 'Mock AI (Guest Mode)',
        attachments: [],
      };

      addMessage(assistantMessage);
      GuestStorageManager.addMessage(currentConversation.id, assistantMessage);
    } catch (error) {
      console.error('Failed to generate mock response:', error);

      // Fallback message on error
      const errorMessage: Message = {
        id: uuidv4(),
        conversation_id: currentConversation.id,
        role: 'assistant',
        content: `**Guest Mode - Demo AI**\n\nI'm a mock AI assistant for testing. Your message was: "${content}"`,
        created_at: new Date().toISOString(),
        metadata: {},
        model_used: 'Mock AI',
        attachments: [],
      };

      addMessage(errorMessage);
      GuestStorageManager.addMessage(currentConversation.id, errorMessage);
    }
  };

  /**
   * Clear all guest data
   */
  const clearGuestData = (): void => {
    GuestStorageManager.clearAll();
    setConversations([]);
    setCurrentConversation(null);
    setMessages([]);
  };

  return {
    createGuestConversation,
    deleteGuestConversation,
    updateGuestConversation,
    sendGuestMessage,
    clearGuestData,
    hasGuestData: GuestStorageManager.hasData(),
  };
};
