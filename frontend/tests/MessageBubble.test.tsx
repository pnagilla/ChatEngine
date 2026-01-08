import { render, screen } from '@testing-library/react';
import { MessageBubble } from '../src/components/molecules/MessageBubble';
import type { Message } from '../src/types';
import { describe, it, expect } from 'vitest';

describe('MessageBubble', () => {
  const mockUserMessage: Message = {
    id: '1',
    conversation_id: 'conv-1',
    role: 'user',
    content: 'Hello, how are you?',
    attachments: [],
    metadata: {},
    created_at: new Date().toISOString(),
  };

  const mockAssistantMessage: Message = {
    id: '2',
    conversation_id: 'conv-1',
    role: 'assistant',
    content: 'I am doing well, thank you!',
    model_used: 'llama3.3-70b',
    attachments: [],
    metadata: {},
    created_at: new Date().toISOString(),
  };

  it('renders user message correctly', () => {
    render(<MessageBubble message={mockUserMessage} />);
    expect(screen.getByText('Hello, how are you?')).toBeInTheDocument();
  });

  it('renders assistant message correctly', () => {
    render(<MessageBubble message={mockAssistantMessage} />);
    expect(screen.getByText('I am doing well, thank you!')).toBeInTheDocument();
  });

  it('displays model name for assistant messages', () => {
    render(<MessageBubble message={mockAssistantMessage} />);
    expect(screen.getByText(/llama3.3-70b/)).toBeInTheDocument();
  });

  it('renders markdown content', () => {
    const markdownMessage: Message = {
      ...mockAssistantMessage,
      content: '**Bold text** and *italic text*',
    };
    render(<MessageBubble message={markdownMessage} />);
    const bold = screen.getByText('Bold text');
    expect(bold.tagName).toBe('STRONG');
  });

  it('renders code blocks', () => {
    const codeMessage: Message = {
      ...mockAssistantMessage,
      content: '```python\nprint("Hello")\n```',
    };
    render(<MessageBubble message={codeMessage} />);
    expect(screen.getByText(/print/)).toBeInTheDocument();
  });

  it('shows streaming indicator when streaming', () => {
    render(<MessageBubble message={mockAssistantMessage} isStreaming={true} />);
    // Check for streaming dots animation
    const bubbles = screen.getAllByRole('presentation');
    expect(bubbles.length).toBeGreaterThan(0);
  });
});
