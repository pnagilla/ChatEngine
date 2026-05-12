import axios, { AxiosInstance, AxiosError } from 'axios';
import type {
  User,
  Conversation,
  Message,
  Model,
  AuthTokens,
  LoginCredentials,
  RegisterData,
} from '../types';
import { useAuthStore } from '../stores/authStore';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api/v1';

class APIClient {
  private client: AxiosInstance;
  private accessToken: string | null = null;
  private refreshToken: string | null = null;

  constructor() {
    this.client = axios.create({
      baseURL: API_BASE_URL,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    // Request interceptor to add auth token
    this.client.interceptors.request.use(
      (config) => {
        if (this.accessToken) {
          config.headers.Authorization = `Bearer ${this.accessToken}`;
        }
        return config;
      },
      (error) => Promise.reject(error)
    );

    // Response interceptor to handle token refresh
    this.client.interceptors.response.use(
      (response) => response,
      async (error: AxiosError) => {
        const originalRequest = error.config as any;

        if (error.response?.status === 401 && !originalRequest._retry) {
          originalRequest._retry = true;

          try {
            const tokens = await this.refreshAccessToken();
            this.setTokens(tokens.access_token, tokens.refresh_token);
            return this.client(originalRequest);
          } catch (refreshError) {
            this.clearTokens();
            useAuthStore.getState().logout();
            window.location.href = '/login';
            return Promise.reject(refreshError);
          }
        }

        return Promise.reject(error);
      }
    );

    // Load tokens from localStorage
    this.loadTokens();
  }

  // Auth methods
  setTokens(accessToken: string, refreshToken: string) {
    this.accessToken = accessToken;
    this.refreshToken = refreshToken;
    localStorage.setItem('access_token', accessToken);
    localStorage.setItem('refresh_token', refreshToken);
  }

  clearTokens() {
    this.accessToken = null;
    this.refreshToken = null;
    localStorage.removeItem('access_token');
    localStorage.removeItem('refresh_token');
  }

  loadTokens() {
    this.accessToken = localStorage.getItem('access_token');
    this.refreshToken = localStorage.getItem('refresh_token');
  }

  async register(data: RegisterData): Promise<User> {
    const response = await this.client.post('/auth/register', data);
    return response.data;
  }

  async login(credentials: LoginCredentials): Promise<AuthTokens> {
    const response = await this.client.post('/auth/login', credentials);
    const tokens = response.data;
    this.setTokens(tokens.access_token, tokens.refresh_token);
    return tokens;
  }

  async logout(): Promise<void> {
    await this.client.post('/auth/logout');
    this.clearTokens();
  }

  async refreshAccessToken(): Promise<AuthTokens> {
    const response = await this.client.post('/auth/refresh', {
      refresh_token: this.refreshToken,
    });
    return response.data;
  }

  // User methods
  async getUserProfile(): Promise<User> {
    const response = await this.client.get('/user/profile');
    return response.data;
  }

  async updateUserProfile(data: Partial<User>): Promise<User> {
    const response = await this.client.put('/user/profile', data);
    return response.data;
  }

  async updateUserPreferences(preferences: Record<string, any>): Promise<User> {
    const response = await this.client.put('/user/preferences', preferences);
    return response.data;
  }

  // Conversation methods
  async getConversations(params?: {
    skip?: number;
    limit?: number;
    archived?: boolean;
  }): Promise<Conversation[]> {
    const response = await this.client.get('/conversations', { params });
    return response.data;
  }

  async getConversation(id: string): Promise<Conversation> {
    const response = await this.client.get(`/conversations/${id}`);
    return response.data;
  }

  async createConversation(data: {
    title?: string;
    metadata?: Record<string, any>;
  }): Promise<Conversation> {
    const response = await this.client.post('/conversations', data);
    return response.data;
  }

  async updateConversation(
    id: string,
    data: {
      title?: string;
      metadata?: Record<string, any>;
      is_archived?: boolean;
    }
  ): Promise<Conversation> {
    const response = await this.client.put(`/conversations/${id}`, data);
    return response.data;
  }

  async deleteConversation(id: string): Promise<void> {
    await this.client.delete(`/conversations/${id}`);
  }

  // Message methods
  async getMessages(conversationId: string): Promise<Message[]> {
    const response = await this.client.get(
      `/conversations/${conversationId}/messages`
    );
    return response.data;
  }

  // Model methods
  async getModels(): Promise<Model[]> {
    const response = await this.client.get('/models');
    return response.data;
  }

  async recommendModel(query: string): Promise<{ recommended_model: string; reasoning: string }> {
    const response = await this.client.post('/models/recommend', { query });
    return response.data;
  }

  // File methods
  async uploadFile(file: File): Promise<any> {
    const formData = new FormData();
    formData.append('file', file);

    const response = await this.client.post('/files/upload', formData, {
      headers: {
        'Content-Type': 'multipart/form-data',
      },
    });
    return response.data;
  }
}

export const apiClient = new APIClient();
