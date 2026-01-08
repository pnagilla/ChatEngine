import React, { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Plus, MessageSquare, Menu, X, Trash2, Edit2, Check } from 'lucide-react';
import { useChatStore } from '../../stores/chatStore';
import { useUIStore } from '../../stores/uiStore';
import { useAuthStore } from '../../stores/authStore';
import { apiClient } from '../../api/client';
import { useGuestChat } from '../../hooks/useGuestChat';
import { GuestStorageManager } from '../../utils/guestStorage';
import { ProfileMenu } from '../molecules/ProfileMenu';
import { ChatEngineLogo } from '../atoms/ChatEngineLogo';
import { format } from 'date-fns';
import toast from 'react-hot-toast';
import type { Conversation } from '../../types';

export const Sidebar: React.FC = () => {
  const navigate = useNavigate();
  const { conversations, currentConversation, setCurrentConversation, setConversations, setMessages } =
    useChatStore();
  const { sidebarOpen, toggleSidebar } = useUIStore();
  const { isGuest } = useAuthStore();
  const { createGuestConversation, updateGuestConversation, deleteGuestConversation } = useGuestChat();
  const [editingId, setEditingId] = useState<string | null>(null);
  const [editTitle, setEditTitle] = useState('');

  const handleNewConversation = async () => {
    try {
      if (isGuest) {
        // Guest mode: create conversation locally
        const newConv = createGuestConversation('New Conversation');
        toast.success('New conversation created (guest mode)');
        navigate(`/chat/${newConv.id}`);
      } else {
        // Authenticated mode: create conversation via API
        const newConv = await apiClient.createConversation({
          title: 'New Conversation',
          metadata: {},
        });
        setConversations([newConv, ...conversations]);
        setCurrentConversation(newConv);
        toast.success('New conversation created!');
        navigate(`/chat/${newConv.id}`);
      }
    } catch (error: any) {
      console.error('Failed to create conversation:', error);
      const errorMessage = error?.response?.data?.detail || 'Failed to create conversation';
      toast.error(errorMessage);
    }
  };

  const handleSelectConversation = async (conversation: Conversation) => {
    try {
      if (isGuest) {
        // Guest mode: just set the current conversation and load from sessionStorage
        setCurrentConversation(conversation);
        const guestMessages = GuestStorageManager.getMessages(conversation.id);
        setMessages(guestMessages);
        navigate(`/chat/${conversation.id}`);
      } else {
        // Authenticated mode: load full conversation and messages from API
        const fullConv = await apiClient.getConversation(conversation.id);
        setCurrentConversation(fullConv);

        // Load messages for this conversation
        const messages = await apiClient.getMessages(conversation.id);
        setMessages(messages);
        navigate(`/chat/${conversation.id}`);
      }
    } catch (error: any) {
      console.error('Failed to load conversation:', error);
      const errorMessage = error?.response?.data?.detail || 'Failed to load conversation';
      toast.error(errorMessage);
    }
  };

  const handleDeleteConversation = async (conversationId: string, e: React.MouseEvent) => {
    e.stopPropagation();

    if (!confirm('Are you sure you want to delete this conversation?')) {
      return;
    }

    try {
      if (isGuest) {
        deleteGuestConversation(conversationId);
        toast.success('Conversation deleted');

        // If we deleted the current conversation, navigate to home
        if (currentConversation?.id === conversationId) {
          setCurrentConversation(null);
          setMessages([]);
          navigate('/chat');
        }
      } else {
        await apiClient.deleteConversation(conversationId);
        setConversations(conversations.filter(c => c.id !== conversationId));
        toast.success('Conversation deleted');

        if (currentConversation?.id === conversationId) {
          setCurrentConversation(null);
          setMessages([]);
          navigate('/chat');
        }
      }
    } catch (error: any) {
      console.error('Failed to delete conversation:', error);
      toast.error('Failed to delete conversation');
    }
  };

  const handleStartEdit = (conversation: Conversation, e: React.MouseEvent) => {
    e.stopPropagation();
    setEditingId(conversation.id);
    setEditTitle(conversation.title);
  };

  const handleSaveEdit = async (conversationId: string, e: React.MouseEvent) => {
    e.stopPropagation();

    if (!editTitle.trim()) {
      toast.error('Title cannot be empty');
      return;
    }

    try {
      if (isGuest) {
        updateGuestConversation(conversationId, { title: editTitle });
        toast.success('Title updated');
      } else {
        await apiClient.updateConversation(conversationId, { title: editTitle });
        const updatedConvs = conversations.map(c =>
          c.id === conversationId ? { ...c, title: editTitle } : c
        );
        setConversations(updatedConvs);

        if (currentConversation?.id === conversationId) {
          setCurrentConversation({ ...currentConversation, title: editTitle });
        }
        toast.success('Title updated');
      }
      setEditingId(null);
      setEditTitle('');
    } catch (error: any) {
      console.error('Failed to update title:', error);
      toast.error('Failed to update title');
    }
  };

  const handleCancelEdit = (e: React.MouseEvent) => {
    e.stopPropagation();
    setEditingId(null);
    setEditTitle('');
  };

  if (!sidebarOpen) {
    return (
      <button
        onClick={toggleSidebar}
        className="fixed top-4 left-4 z-50 p-2 rounded-lg bg-white dark:bg-gray-800
                   shadow-lg hover:shadow-xl transition-shadow"
      >
        <Menu className="w-6 h-6" />
      </button>
    );
  }

  return (
    <div className="w-80 bg-gray-50 dark:bg-gray-900 border-r border-gray-200 dark:border-gray-700 flex flex-col h-full">
      {/* Header */}
      <div className="p-4 border-b border-gray-200 dark:border-gray-700">
        <div className="flex items-center justify-between mb-4">
          <div className="flex items-center space-x-3">
            <ChatEngineLogo size={40} />
            <h1 className="text-xl font-bold text-gray-900 dark:text-white">
              Chat Engine
            </h1>
          </div>
          <button
            onClick={toggleSidebar}
            className="p-2 rounded-lg hover:bg-gray-200 dark:hover:bg-gray-800"
          >
            <X className="w-5 h-5" />
          </button>
        </div>

        <button
          onClick={handleNewConversation}
          className="w-full flex items-center justify-center space-x-2 px-4 py-2
                   bg-primary-600 hover:bg-primary-700 text-white rounded-lg
                   transition-colors"
        >
          <Plus className="w-5 h-5" />
          <span>New Conversation</span>
        </button>
      </div>

      {/* Conversations List */}
      <div className="flex-1 overflow-y-auto p-4 space-y-2">
        {conversations.length === 0 ? (
          <div className="text-center text-gray-500 dark:text-gray-400 mt-8">
            <MessageSquare className="w-12 h-12 mx-auto mb-2 opacity-50" />
            <p>No conversations yet</p>
            <p className="text-sm mt-1">Start a new conversation to begin</p>
          </div>
        ) : (
          [...conversations]
            .sort((a, b) => new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime())
            .map((conv) => (
            <div
              key={conv.id}
              className={`group relative p-3 rounded-lg transition-colors ${
                currentConversation?.id === conv.id
                  ? 'bg-primary-100 dark:bg-primary-900 text-primary-900 dark:text-primary-100'
                  : 'hover:bg-gray-100 dark:hover:bg-gray-800 text-gray-900 dark:text-gray-100'
              }`}
            >
              {editingId === conv.id ? (
                // Edit mode
                <div className="flex items-center space-x-2" onClick={(e) => e.stopPropagation()}>
                  <MessageSquare className="w-5 h-5 flex-shrink-0" />
                  <input
                    type="text"
                    value={editTitle}
                    onChange={(e) => setEditTitle(e.target.value)}
                    onKeyDown={(e) => {
                      if (e.key === 'Enter') handleSaveEdit(conv.id, e as any);
                      if (e.key === 'Escape') handleCancelEdit(e as any);
                    }}
                    className="flex-1 px-2 py-1 text-sm border border-gray-300 dark:border-gray-600 rounded
                             bg-white dark:bg-gray-700 focus:outline-none focus:ring-2 focus:ring-primary-500"
                    autoFocus
                  />
                  <button
                    onClick={(e) => handleSaveEdit(conv.id, e)}
                    className="p-1 hover:bg-gray-200 dark:hover:bg-gray-700 rounded"
                    title="Save"
                  >
                    <Check className="w-4 h-4 text-green-600 dark:text-green-400" />
                  </button>
                  <button
                    onClick={handleCancelEdit}
                    className="p-1 hover:bg-gray-200 dark:hover:bg-gray-700 rounded"
                    title="Cancel"
                  >
                    <X className="w-4 h-4 text-red-600 dark:text-red-400" />
                  </button>
                </div>
              ) : (
                // View mode
                <div
                  onClick={() => handleSelectConversation(conv)}
                  className="cursor-pointer"
                >
                  <div className="flex items-start space-x-2">
                    <MessageSquare className="w-5 h-5 mt-0.5 flex-shrink-0" />
                    <div className="flex-1 min-w-0">
                      <p className="font-medium truncate">{conv.title}</p>
                      <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                        {format(new Date(conv.updated_at), 'MMM d, HH:mm')}
                      </p>
                    </div>
                    <div className="flex items-center space-x-1 opacity-0 group-hover:opacity-100 transition-opacity">
                      <button
                        onClick={(e) => handleStartEdit(conv, e)}
                        className="p-1 hover:bg-gray-200 dark:hover:bg-gray-700 rounded"
                        title="Edit title"
                      >
                        <Edit2 className="w-4 h-4" />
                      </button>
                      <button
                        onClick={(e) => handleDeleteConversation(conv.id, e)}
                        className="p-1 hover:bg-red-100 dark:hover:bg-red-900 rounded"
                        title="Delete conversation"
                      >
                        <Trash2 className="w-4 h-4 text-red-600 dark:text-red-400" />
                      </button>
                    </div>
                  </div>
                </div>
              )}
            </div>
          ))
        )}
      </div>

      {/* Footer with Profile Menu */}
      <div className="p-4 border-t border-gray-200 dark:border-gray-700 space-y-3">
        {isGuest && (
          <div className="p-2 bg-yellow-100 dark:bg-yellow-900 rounded-lg">
            <p className="text-xs text-yellow-800 dark:text-yellow-200 text-center font-medium">
              Guest Mode - Data will be cleared on tab close
            </p>
          </div>
        )}

        {/* Profile Menu */}
        <ProfileMenu />

        <p className="text-xs text-gray-500 dark:text-gray-400 text-center">
          Chat Engine v1.0.0
        </p>
      </div>
    </div>
  );
};
