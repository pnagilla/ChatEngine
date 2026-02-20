import React, { useState, useRef } from 'react';
import { Send, Paperclip, Square } from 'lucide-react';
import { ModelSelector } from './ModelSelector';

interface MessageInputProps {
  onSend: (content: string, selectedModel?: string) => void;
  onStop?: () => void;
  isStreaming?: boolean;
  disabled?: boolean;
  selectedModel?: string;
  onModelChange?: (model: string) => void;
}

export const MessageInput: React.FC<MessageInputProps> = ({
  onSend,
  onStop,
  isStreaming = false,
  disabled = false,
  selectedModel = 'auto',
  onModelChange,
}) => {
  const [message, setMessage] = useState('');
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    if (message.trim() && !isStreaming) {
      // Pass selected model (only if not 'auto')
      const modelToUse = selectedModel === 'auto' ? undefined : selectedModel;
      console.log('[MessageInput] Sending message with model:', { selectedModel, modelToUse });
      onSend(message.trim(), modelToUse);
      setMessage('');
      if (textareaRef.current) {
        textareaRef.current.style.height = 'auto';
      }
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit(e);
    }
  };

  const handleTextareaChange = (e: React.ChangeEvent<HTMLTextAreaElement>) => {
    setMessage(e.target.value);

    // Auto-resize textarea
    e.target.style.height = 'auto';
    e.target.style.height = `${Math.min(e.target.scrollHeight, 200)}px`;
  };

  return (
    <form onSubmit={handleSubmit} className="border-t border-gray-200 dark:border-gray-700 bg-white dark:bg-gray-900">
      <div className="max-w-4xl mx-auto p-4">
        {/* Model Selector */}
        {onModelChange && (
          <div className="mb-3">
            <ModelSelector
              selectedModel={selectedModel}
              onModelChange={onModelChange}
            />
          </div>
        )}

        <div className="flex items-end space-x-2">
          {/* File Attachment Button */}
          <button
            type="button"
            className="p-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-800
                     text-gray-600 dark:text-gray-400 transition-colors"
            disabled={disabled || isStreaming}
            title="Attach file"
          >
            <Paperclip className="w-5 h-5" />
          </button>

          {/* Message Input */}
          <textarea
            ref={textareaRef}
            value={message}
            onChange={handleTextareaChange}
            onKeyDown={handleKeyDown}
            placeholder="Type your message... (Shift+Enter for new line)"
            className="flex-1 resize-none rounded-lg border border-gray-300 dark:border-gray-600
                     bg-white dark:bg-gray-800 px-4 py-3 text-gray-900 dark:text-gray-100
                     placeholder-gray-500 dark:placeholder-gray-400 focus:outline-none
                     focus:ring-2 focus:ring-primary-500 focus:border-transparent
                     min-h-[52px] max-h-[200px]"
            disabled={disabled || isStreaming}
            rows={1}
          />

          {/* Send/Stop Button */}
          {isStreaming ? (
            <button
              type="button"
              onClick={onStop}
              className="p-3 rounded-lg bg-red-600 hover:bg-red-700 text-white
                       transition-colors flex items-center justify-center"
              title="Stop generation"
            >
              <Square className="w-5 h-5" fill="currentColor" />
            </button>
          ) : (
            <button
              type="submit"
              disabled={!message.trim() || disabled}
              className="p-3 rounded-lg bg-primary-600 hover:bg-primary-700
                       disabled:bg-gray-400 disabled:cursor-not-allowed text-white
                       transition-colors flex items-center justify-center"
              title="Send message (Enter)"
            >
              <Send className="w-5 h-5" />
            </button>
          )}
        </div>

        {/* Character Count */}
        {message.length > 0 && (
          <div className="mt-2 text-xs text-gray-500 text-right">
            {message.length} characters
          </div>
        )}
      </div>
    </form>
  );
};
