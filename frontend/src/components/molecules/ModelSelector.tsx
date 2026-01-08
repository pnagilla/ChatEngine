import React, { useState } from 'react';
import { ChevronDown, Sparkles, Zap, Code, Pencil, Brain, Box } from 'lucide-react';

export interface ModelOption {
  key: string;
  name: string;
  icon: React.ReactNode;
  description: string;
  color: string;
}

const MODELS: ModelOption[] = [
  {
    key: 'auto',
    name: 'Auto Select (Recommended)',
    icon: <Sparkles className="w-4 h-4" />,
    description: 'Automatically selects the best model based on your prompt',
    color: 'text-purple-600 dark:text-purple-400'
  },
  {
    key: 'llama-3.3-70b-versatile',
    name: 'Llama 3.3 70B',
    icon: <Brain className="w-4 h-4" />,
    description: 'Best for reasoning and general tasks',
    color: 'text-blue-600 dark:text-blue-400'
  },
  {
    key: 'meta-llama/llama-4-maverick-17b-128e-instruct',
    name: 'Llama 4 Maverick 17B',
    icon: <Code className="w-4 h-4" />,
    description: 'Best for code generation and debugging',
    color: 'text-green-600 dark:text-green-400'
  },
  {
    key: 'meta-llama/llama-4-scout-17b-16e-instruct',
    name: 'Llama 4 Scout 17B',
    icon: <Pencil className="w-4 h-4" />,
    description: 'Best for creative writing and stories',
    color: 'text-pink-600 dark:text-pink-400'
  },
  {
    key: 'qwen/qwen3-32b',
    name: 'Qwen3 32B',
    icon: <Box className="w-4 h-4" />,
    description: 'Multilingual & long-context reasoning',
    color: 'text-indigo-600 dark:text-indigo-400'
  },
  {
    key: 'moonshotai/kimi-k2-instruct',
    name: 'Kimi K2',
    icon: <Brain className="w-4 h-4" />,
    description: 'Strong analysis and instruction-following',
    color: 'text-teal-600 dark:text-teal-400'
  },
  {
    key: 'llama-3.1-8b-instant',
    name: 'Llama 3.1 8B Instant',
    icon: <Zap className="w-4 h-4" />,
    description: 'Fastest responses for simple queries',
    color: 'text-yellow-600 dark:text-yellow-400'
  }
];

interface ModelSelectorProps {
  selectedModel: string;
  onModelChange: (modelKey: string) => void;
  className?: string;
}

export const ModelSelector: React.FC<ModelSelectorProps> = ({
  selectedModel,
  onModelChange,
  className = ''
}) => {
  const [isOpen, setIsOpen] = useState(false);

  const currentModel = MODELS.find(m => m.key === selectedModel) || MODELS[0];

  return (
    <div className={`relative ${className}`}>
      {/* Dropdown Button */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="flex items-center space-x-2 px-3 py-1.5 text-sm rounded-lg border border-gray-300 dark:border-gray-600 bg-white dark:bg-gray-800 hover:bg-gray-50 dark:hover:bg-gray-700 transition-colors"
      >
        <span className={currentModel.color}>{currentModel.icon}</span>
        <span className="text-gray-700 dark:text-gray-300">{currentModel.name}</span>
        <ChevronDown className={`w-4 h-4 text-gray-500 transition-transform ${isOpen ? 'rotate-180' : ''}`} />
      </button>

      {/* Dropdown Menu */}
      {isOpen && (
        <>
          {/* Backdrop */}
          <div
            className="fixed inset-0 z-10"
            onClick={() => setIsOpen(false)}
          />

          {/* Menu */}
          <div className="absolute bottom-full left-0 mb-2 w-80 bg-white dark:bg-gray-800 rounded-lg shadow-xl border border-gray-200 dark:border-gray-700 z-20 max-h-96 overflow-y-auto">
            <div className="p-2">
              <div className="text-xs font-semibold text-gray-500 dark:text-gray-400 px-3 py-2">
                Select AI Model
              </div>
              {MODELS.map((model) => (
                <button
                  key={model.key}
                  onClick={() => {
                    onModelChange(model.key);
                    setIsOpen(false);
                  }}
                  className={`w-full flex items-start space-x-3 px-3 py-2.5 rounded-lg transition-colors ${
                    selectedModel === model.key
                      ? 'bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800'
                      : 'hover:bg-gray-100 dark:hover:bg-gray-700'
                  }`}
                >
                  <span className={`mt-0.5 ${model.color}`}>{model.icon}</span>
                  <div className="flex-1 text-left">
                    <div className="flex items-center justify-between">
                      <span className="text-sm font-medium text-gray-900 dark:text-white">
                        {model.name}
                      </span>
                      {selectedModel === model.key && (
                        <span className="text-xs text-blue-600 dark:text-blue-400">✓</span>
                      )}
                    </div>
                    <p className="text-xs text-gray-500 dark:text-gray-400 mt-0.5">
                      {model.description}
                    </p>
                  </div>
                </button>
              ))}
            </div>
          </div>
        </>
      )}
    </div>
  );
};
