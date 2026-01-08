import React from 'react';
import ReactMarkdown from 'react-markdown';
import remarkGfm from 'remark-gfm';
import { Prism as SyntaxHighlighter } from 'react-syntax-highlighter';
import { vscDarkPlus } from 'react-syntax-highlighter/dist/esm/styles/prism';
import { Copy, Check } from 'lucide-react';
import type { Message } from '../../types';
import { format } from 'date-fns';

interface MessageBubbleProps {
  message: Message;
  isStreaming?: boolean;
  modelSelectionInfo?: {
    selectedModel: string;
    score: number;
    reason: string;
    alternatives: Array<{
      model: string;
      model_name: string;
      content: string;
      score: number;
      reason: string;
    }>;
  } | null;
}

export const MessageBubble: React.FC<MessageBubbleProps> = ({
  message,
  isStreaming = false,
  modelSelectionInfo = null,
}) => {
  const [copiedCode, setCopiedCode] = React.useState<string | null>(null);
  const [showAlternatives, setShowAlternatives] = React.useState(false);
  const isUser = message.role === 'user';

  const handleCopyCode = (code: string) => {
    navigator.clipboard.writeText(code);
    setCopiedCode(code);
    setTimeout(() => setCopiedCode(null), 2000);
  };

  return (
    <div
      className={`flex ${isUser ? 'justify-end' : 'justify-start'} mb-4`}
    >
      <div
        className={`max-w-[80%] rounded-lg px-4 py-3 relative group ${
          isUser
            ? 'bg-primary-600 text-white'
            : 'bg-gray-100 dark:bg-gray-800 text-gray-900 dark:text-gray-100'
        }`}
      >
        {/* Message Content */}
        <div className="prose prose-sm dark:prose-invert max-w-none">
          {isStreaming && !message.content ? (
            // Show "Thinking..." when streaming but no content yet
            <div className="flex items-center space-x-2 text-gray-500 dark:text-gray-400">
              <span>Thinking</span>
              <span className="flex space-x-1">
                <span className="w-1.5 h-1.5 bg-current rounded-full animate-bounce" />
                <span className="w-1.5 h-1.5 bg-current rounded-full animate-bounce delay-100" />
                <span className="w-1.5 h-1.5 bg-current rounded-full animate-bounce delay-200" />
              </span>
            </div>
          ) : (
            <ReactMarkdown
              remarkPlugins={[remarkGfm]}
              components={{
                code({ node, className, children, ...props }) {
                  const match = /language-(\w+)/.exec(className || '');
                  const code = String(children).replace(/\n$/, '');
                  const inline = !className;

                  // eslint-disable-next-line @typescript-eslint/no-unused-vars
                  const { ref, ...restProps } = props as any;

                  return !inline && match ? (
                    <div className="relative group">
                      <button
                        onClick={() => handleCopyCode(code)}
                        className="absolute right-2 top-2 p-1.5 rounded bg-gray-700 hover:bg-gray-600
                                   opacity-0 group-hover:opacity-100 transition-opacity"
                        title="Copy code"
                      >
                        {copiedCode === code ? (
                          <Check className="w-4 h-4 text-green-400" />
                        ) : (
                          <Copy className="w-4 h-4 text-gray-300" />
                        )}
                      </button>
                      <SyntaxHighlighter
                        style={vscDarkPlus as any}
                        language={match[1]}
                        PreTag="div"
                      >
                        {code}
                      </SyntaxHighlighter>
                    </div>
                  ) : (
                    <code className={className} {...restProps}>
                      {children}
                    </code>
                  );
                },
              }}
            >
              {message.content}
            </ReactMarkdown>
          )}
        </div>

        {/* Streaming Indicator */}
        {isStreaming && message.content && (
          <div className="flex items-center mt-2 text-xs text-gray-500">
            <span className="flex space-x-1">
              <span className="w-2 h-2 bg-current rounded-full animate-bounce" />
              <span className="w-2 h-2 bg-current rounded-full animate-bounce delay-100" />
              <span className="w-2 h-2 bg-current rounded-full animate-bounce delay-200" />
            </span>
          </div>
        )}

        {/* Message Metadata */}
        <div className="flex items-center justify-between mt-2 text-xs opacity-70">
          <span>{format(new Date(message.created_at), 'HH:mm')}</span>
          {message.model_used && !isUser && (
            <span className="ml-2 text-xs">via {message.model_used}</span>
          )}
        </div>

        {/* Model Selection Tooltip - Shows on hover at bottom for assistant messages */}
        {!isUser && modelSelectionInfo && (
          <div className="absolute top-full left-0 mt-2 opacity-0 invisible group-hover:opacity-100 group-hover:visible transition-all duration-200 z-10 pointer-events-none">
            <div className="bg-gradient-to-r from-blue-600 to-indigo-600 text-white px-4 py-3 rounded-lg shadow-lg max-w-sm">
              <div className="flex items-start space-x-2">
                <svg className="w-4 h-4 flex-shrink-0 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path strokeLinecap="round" strokeLinejoin="round" strokeWidth={2} d="M9 12l2 2 4-4m6 2a9 9 0 11-18 0 9 9 0 0118 0z" />
                </svg>
                <div className="flex-1 min-w-0">
                  <p className="text-xs font-semibold mb-1">
                    {modelSelectionInfo.selectedModel} - Score: {modelSelectionInfo.score}/10
                  </p>
                  <p className="text-xs opacity-90">
                    {modelSelectionInfo.reason}
                  </p>
                </div>
              </div>
              {/* Arrow pointing up */}
              <div className="absolute bottom-full left-4 w-0 h-0 border-l-4 border-l-transparent border-r-4 border-r-transparent border-b-4 border-b-indigo-600"></div>
            </div>
          </div>
        )}
      </div>

      {/* Alternative Responses Section */}
      {!isUser && modelSelectionInfo && modelSelectionInfo.alternatives.length > 0 && (
        <div className="mt-2">
          <button
            onClick={() => setShowAlternatives(!showAlternatives)}
            className="text-sm text-blue-600 dark:text-blue-400 hover:underline flex items-center space-x-1"
          >
            <span>{showAlternatives ? '▼' : '▶'}</span>
            <span>See other responses ({modelSelectionInfo.alternatives.length})</span>
          </button>

          {showAlternatives && (
            <div className="mt-3 space-y-3">
              {modelSelectionInfo.alternatives.map((alt, index) => (
                <div
                  key={alt.model}
                  className="border border-gray-200 dark:border-gray-700 rounded-lg p-3 bg-gray-50 dark:bg-gray-800/50"
                >
                  <div className="flex items-center justify-between mb-2">
                    <div className="flex items-center space-x-2">
                      <span className="text-xs font-semibold text-gray-700 dark:text-gray-300">
                        {alt.model_name}
                      </span>
                      <span className="text-xs px-2 py-0.5 rounded-full bg-gray-200 dark:bg-gray-700 text-gray-600 dark:text-gray-400">
                        Score: {alt.score}/10
                      </span>
                    </div>
                  </div>
                  <p className="text-xs text-gray-600 dark:text-gray-400 italic mb-2">
                    {alt.reason}
                  </p>
                  <div className="prose prose-sm dark:prose-invert max-w-none">
                    <ReactMarkdown
                      remarkPlugins={[remarkGfm]}
                      components={{
                        code({ node, className, children, ...props }) {
                          const match = /language-(\w+)/.exec(className || '');
                          const code = String(children).replace(/\n$/, '');
                          const inline = !className;

                          // eslint-disable-next-line @typescript-eslint/no-unused-vars
                          const { ref, ...restProps } = props as any;

                          return !inline && match ? (
                            <div className="relative group">
                              <SyntaxHighlighter
                                style={vscDarkPlus as any}
                                language={match[1]}
                                PreTag="div"
                              >
                                {code}
                              </SyntaxHighlighter>
                            </div>
                          ) : (
                            <code className={className} {...restProps}>
                              {children}
                            </code>
                          );
                        },
                      }}
                    >
                      {alt.content}
                    </ReactMarkdown>
                  </div>
                </div>
              ))}
            </div>
          )}
        </div>
      )}
    </div>
  );
};
