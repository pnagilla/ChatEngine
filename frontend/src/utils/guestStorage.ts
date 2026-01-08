import type { Conversation, Message } from '../types';

const GUEST_CONVERSATIONS_KEY = 'guest_conversations';
const GUEST_MESSAGES_KEY = 'guest_messages';
const GUEST_CURRENT_CONVERSATION_KEY = 'guest_current_conversation';

export class GuestStorageManager {
  /**
   * Save a conversation to sessionStorage
   */
  static saveConversation(conversation: Conversation): void {
    const conversations = this.getConversations();
    const existingIndex = conversations.findIndex((c) => c.id === conversation.id);

    if (existingIndex >= 0) {
      conversations[existingIndex] = conversation;
    } else {
      conversations.unshift(conversation);
    }

    sessionStorage.setItem(GUEST_CONVERSATIONS_KEY, JSON.stringify(conversations));
  }

  /**
   * Get all conversations from sessionStorage
   */
  static getConversations(): Conversation[] {
    const stored = sessionStorage.getItem(GUEST_CONVERSATIONS_KEY);
    if (!stored) return [];

    try {
      return JSON.parse(stored);
    } catch (error) {
      console.error('Failed to parse guest conversations:', error);
      return [];
    }
  }

  /**
   * Get a specific conversation by ID
   */
  static getConversation(id: string): Conversation | null {
    const conversations = this.getConversations();
    return conversations.find((c) => c.id === id) || null;
  }

  /**
   * Delete a conversation
   */
  static deleteConversation(id: string): void {
    const conversations = this.getConversations();
    const filtered = conversations.filter((c) => c.id !== id);
    sessionStorage.setItem(GUEST_CONVERSATIONS_KEY, JSON.stringify(filtered));

    // Also delete associated messages
    this.deleteMessagesForConversation(id);
  }

  /**
   * Update a conversation
   */
  static updateConversation(id: string, updates: Partial<Conversation>): void {
    const conversations = this.getConversations();
    const index = conversations.findIndex((c) => c.id === id);

    if (index >= 0) {
      conversations[index] = {
        ...conversations[index],
        ...updates,
        updated_at: new Date().toISOString(),
      };
      sessionStorage.setItem(GUEST_CONVERSATIONS_KEY, JSON.stringify(conversations));
    }
  }

  /**
   * Save messages for a conversation
   */
  static saveMessages(conversationId: string, messages: Message[]): void {
    const allMessages = this.getAllMessages();
    allMessages[conversationId] = messages;
    sessionStorage.setItem(GUEST_MESSAGES_KEY, JSON.stringify(allMessages));
  }

  /**
   * Get messages for a conversation
   */
  static getMessages(conversationId: string): Message[] {
    const allMessages = this.getAllMessages();
    return allMessages[conversationId] || [];
  }

  /**
   * Add a message to a conversation
   */
  static addMessage(conversationId: string, message: Message): void {
    const messages = this.getMessages(conversationId);
    messages.push(message);
    this.saveMessages(conversationId, messages);
  }

  /**
   * Get all messages (internal helper)
   */
  private static getAllMessages(): Record<string, Message[]> {
    const stored = sessionStorage.getItem(GUEST_MESSAGES_KEY);
    if (!stored) return {};

    try {
      return JSON.parse(stored);
    } catch (error) {
      console.error('Failed to parse guest messages:', error);
      return {};
    }
  }

  /**
   * Delete messages for a conversation
   */
  private static deleteMessagesForConversation(conversationId: string): void {
    const allMessages = this.getAllMessages();
    delete allMessages[conversationId];
    sessionStorage.setItem(GUEST_MESSAGES_KEY, JSON.stringify(allMessages));
  }

  /**
   * Set current conversation
   */
  static setCurrentConversation(conversation: Conversation | null): void {
    if (conversation) {
      sessionStorage.setItem(GUEST_CURRENT_CONVERSATION_KEY, JSON.stringify(conversation));
    } else {
      sessionStorage.removeItem(GUEST_CURRENT_CONVERSATION_KEY);
    }
  }

  /**
   * Get current conversation
   */
  static getCurrentConversation(): Conversation | null {
    const stored = sessionStorage.getItem(GUEST_CURRENT_CONVERSATION_KEY);
    if (!stored) return null;

    try {
      return JSON.parse(stored);
    } catch (error) {
      console.error('Failed to parse current conversation:', error);
      return null;
    }
  }

  /**
   * Clear all guest data from sessionStorage
   */
  static clearAll(): void {
    sessionStorage.removeItem(GUEST_CONVERSATIONS_KEY);
    sessionStorage.removeItem(GUEST_MESSAGES_KEY);
    sessionStorage.removeItem(GUEST_CURRENT_CONVERSATION_KEY);
  }

  /**
   * Check if there is any guest data
   */
  static hasData(): boolean {
    return (
      sessionStorage.getItem(GUEST_CONVERSATIONS_KEY) !== null ||
      sessionStorage.getItem(GUEST_MESSAGES_KEY) !== null
    );
  }
}
