export interface User {
  id: string;
  email: string;
  full_name?: string;
  preferences: UserPreferences;
  created_at: string;
  is_active: boolean;
}

export interface UserPreferences {
  theme?: 'light' | 'dark' | 'auto';
  language?: string;
  default_model?: string;
  ui_density?: 'compact' | 'comfortable' | 'spacious';
  use_dual_models?: boolean;
}

export interface Conversation {
  id: string;
  user_id: string;
  title: string;
  created_at: string;
  updated_at: string;
  metadata: Record<string, any>;
  is_archived: boolean;
  messages?: Message[];
}

export interface Message {
  id: string;
  conversation_id: string;
  role: 'user' | 'assistant' | 'system';
  content: string;
  model_used?: string;
  parent_message_id?: string;
  attachments: Attachment[];
  metadata: Record<string, any>;
  created_at: string;
  edited_at?: string;
}

export interface Attachment {
  id: string;
  filename: string;
  file_type: string;
  file_size: number;
  url?: string;
}

export interface StreamToken {
  type: 'token' | 'error' | 'done';
  content: string;
  message_id?: string;
  model_used?: string;
  done: boolean;
  total_tokens?: number;
}

export interface Model {
  name: string;
  display_name: string;
  capabilities: string[];
  max_tokens: number;
  avg_response_time: number;
  priority: string;
  available: boolean;
  description?: string;
}

export interface AuthTokens {
  access_token: string;
  refresh_token: string;
  token_type: string;
}

export interface LoginCredentials {
  email: string;
  password: string;
}

export interface RegisterData extends LoginCredentials {
  full_name?: string;
}

export interface ChatMessage {
  type: 'chat';
  conversation_id: string;
  content: string;
  model?: string;
  use_dual_models?: boolean;
}

export interface WebSocketMessage {
  type: string;
  [key: string]: any;
}
