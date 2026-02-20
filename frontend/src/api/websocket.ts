import type { ChatMessage, WebSocketMessage } from '../types';

export class WebSocketClient {
  private ws: WebSocket | null = null;
  private url: string;
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  private reconnectDelay = 1000;
  private messageHandlers: Set<(message: WebSocketMessage) => void> = new Set();
  private shouldReconnect: boolean = true;
  private _connectionId: string | null = null; // Stored for future use

  constructor(url?: string) {
    this.url = url || this.getWebSocketURL();
  }

  private getWebSocketURL(): string {
    // Use environment variable if available, otherwise construct from window.location
    const envWsUrl = import.meta.env.VITE_WS_BASE_URL;
    if (envWsUrl) {
      return `${envWsUrl}/ws/chat`;
    }
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const host = window.location.host;
    return `${protocol}//${host}/ws/chat`;
  }

  connect(token?: string): Promise<void> {
    this.shouldReconnect = true;
    return new Promise((resolve, reject) => {
      try {
        const wsUrl = token ? `${this.url}?token=${token}` : this.url;
        this.ws = new WebSocket(wsUrl);

        this.ws.onopen = () => {
          console.log('WebSocket connected');
          this.reconnectAttempts = 0;
        };

        this.ws.onmessage = (event) => {
          try {
            const message = JSON.parse(event.data);

            // Handle connection confirmation
            if (message.type === 'connected') {
              this._connectionId = message.connection_id;
              resolve();
            }

            // Notify all handlers
            this.messageHandlers.forEach((handler) => handler(message));
          } catch (error) {
            console.error('Failed to parse WebSocket message:', error);
          }
        };

        this.ws.onerror = (error) => {
          console.error('WebSocket error:', error);
          reject(error);
        };

        this.ws.onclose = () => {
          console.log('WebSocket disconnected');
          if (this.shouldReconnect) {
            this.attemptReconnect();
          }
        };
      } catch (error) {
        reject(error);
      }
    });
  }

  private attemptReconnect() {
    if (this.reconnectAttempts < this.maxReconnectAttempts) {
      this.reconnectAttempts++;
      const delay = this.reconnectDelay * Math.pow(2, this.reconnectAttempts - 1);

      console.log(`Attempting to reconnect in ${delay}ms (attempt ${this.reconnectAttempts})`);

      setTimeout(() => {
        this.connect();
      }, delay);
    } else {
      console.error('Max reconnection attempts reached');
    }
  }

  disconnect() {
    this.shouldReconnect = false;
    if (this.ws) {
      this.ws.close();
      this.ws = null;
      this._connectionId = null;
    }
  }

  sendMessage(message: WebSocketMessage) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(message));
    } else {
      console.error('WebSocket is not connected');
    }
  }

  sendChatMessage(conversationId: string, content: string, model?: string, useDualModels?: boolean) {
    const message: ChatMessage = {
      type: 'chat',
      conversation_id: conversationId,
      content,
      model,
      use_dual_models: useDualModels || false,
    };
    console.log('[WebSocket] Sending chat message:', { model, useDualModels, messageKeys: Object.keys(message) });
    this.sendMessage(message);
  }

  stopGeneration() {
    this.sendMessage({ type: 'stop' });
  }

  onMessage(handler: (message: WebSocketMessage) => void) {
    this.messageHandlers.add(handler);
    return () => this.messageHandlers.delete(handler);
  }

  isConnected(): boolean {
    return this.ws !== null && this.ws.readyState === WebSocket.OPEN;
  }

  getConnectionId(): string | null {
    return this._connectionId;
  }
}

export const wsClient = new WebSocketClient();
