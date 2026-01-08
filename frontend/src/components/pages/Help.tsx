import React from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, MessageCircle, Settings, User, Zap, HelpCircle, Mail } from 'lucide-react';

export const Help: React.FC = () => {
  const navigate = useNavigate();

  const faqs = [
    {
      question: 'What is ChatEngine?',
      answer: 'ChatEngine is an advanced multi-model AI chat application that intelligently selects the best AI model for your queries, providing high-quality responses by comparing multiple models.',
    },
    {
      question: 'How does intelligent model selection work?',
      answer: 'When you send a message, ChatEngine queries multiple AI models simultaneously, evaluates their responses based on quality, structure, and relevance, then shows you the best answer along with which model was selected and why.',
    },
    {
      question: 'Can I use ChatEngine without registering?',
      answer: 'Yes! You can use Guest Mode to try ChatEngine without creating an account. However, your conversations won\'t be saved and will be cleared when you close the tab.',
    },
    {
      question: 'Which AI models are available?',
      answer: 'ChatEngine currently uses Llama 3.3 70B (powerful, comprehensive responses) and Llama 3.1 8B (fast, concise responses). The system automatically selects the best one for each query.',
    },
    {
      question: 'How do I change my settings?',
      answer: 'Click on your profile menu at the bottom of the sidebar, then select "Settings". You can customize your theme, enable/disable intelligent model selection, and set your default model.',
    },
    {
      question: 'Is my data secure?',
      answer: 'Yes! All conversations are stored securely, and we use industry-standard encryption for data transmission. Guest mode conversations are only stored locally in your browser.',
    },
  ];

  return (
    <div className="min-h-screen bg-gray-50 dark:bg-gray-900">
      {/* Header */}
      <div className="bg-white dark:bg-gray-800 border-b border-gray-200 dark:border-gray-700">
        <div className="max-w-4xl mx-auto px-4 py-4">
          <div className="flex items-center space-x-4">
            <button
              onClick={() => navigate(-1)}
              className="p-2 hover:bg-gray-100 dark:hover:bg-gray-700 rounded-lg transition-colors"
            >
              <ArrowLeft className="w-5 h-5" />
            </button>
            <div>
              <h1 className="text-2xl font-bold text-gray-900 dark:text-white">
                Help & Support
              </h1>
              <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
                Get answers to common questions and learn how to use ChatEngine
              </p>
            </div>
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="max-w-4xl mx-auto px-4 py-8 space-y-8">
        {/* Quick Actions */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <button
            onClick={() => navigate('/profile')}
            className="bg-white dark:bg-gray-800 p-6 rounded-lg border border-gray-200 dark:border-gray-700 hover:border-blue-500 dark:hover:border-blue-500 transition-colors text-left"
          >
            <User className="w-8 h-8 text-blue-600 dark:text-blue-400 mb-3" />
            <h3 className="font-medium text-gray-900 dark:text-white mb-1">Profile</h3>
            <p className="text-sm text-gray-600 dark:text-gray-400">
              Manage your account settings
            </p>
          </button>

          <button
            onClick={() => navigate('/settings')}
            className="bg-white dark:bg-gray-800 p-6 rounded-lg border border-gray-200 dark:border-gray-700 hover:border-blue-500 dark:hover:border-blue-500 transition-colors text-left"
          >
            <Settings className="w-8 h-8 text-blue-600 dark:text-blue-400 mb-3" />
            <h3 className="font-medium text-gray-900 dark:text-white mb-1">Settings</h3>
            <p className="text-sm text-gray-600 dark:text-gray-400">
              Customize your experience
            </p>
          </button>

          <button
            onClick={() => navigate('/')}
            className="bg-white dark:bg-gray-800 p-6 rounded-lg border border-gray-200 dark:border-gray-700 hover:border-blue-500 dark:hover:border-blue-500 transition-colors text-left"
          >
            <MessageCircle className="w-8 h-8 text-blue-600 dark:text-blue-400 mb-3" />
            <h3 className="font-medium text-gray-900 dark:text-white mb-1">Start Chatting</h3>
            <p className="text-sm text-gray-600 dark:text-gray-400">
              Begin a new conversation
            </p>
          </button>
        </div>

        {/* Features Section */}
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
          <h2 className="text-xl font-bold text-gray-900 dark:text-white mb-4 flex items-center">
            <Zap className="w-6 h-6 mr-2 text-yellow-500" />
            Key Features
          </h2>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div className="flex items-start space-x-3">
              <div className="flex-shrink-0 w-8 h-8 bg-blue-100 dark:bg-blue-900/20 rounded-lg flex items-center justify-center">
                <span className="text-blue-600 dark:text-blue-400 font-bold">1</span>
              </div>
              <div>
                <h4 className="font-medium text-gray-900 dark:text-white">Intelligent Selection</h4>
                <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
                  Automatically chooses the best AI model for each query
                </p>
              </div>
            </div>

            <div className="flex items-start space-x-3">
              <div className="flex-shrink-0 w-8 h-8 bg-blue-100 dark:bg-blue-900/20 rounded-lg flex items-center justify-center">
                <span className="text-blue-600 dark:text-blue-400 font-bold">2</span>
              </div>
              <div>
                <h4 className="font-medium text-gray-900 dark:text-white">Real-time Streaming</h4>
                <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
                  See responses as they're generated in real-time
                </p>
              </div>
            </div>

            <div className="flex items-start space-x-3">
              <div className="flex-shrink-0 w-8 h-8 bg-blue-100 dark:bg-blue-900/20 rounded-lg flex items-center justify-center">
                <span className="text-blue-600 dark:text-blue-400 font-bold">3</span>
              </div>
              <div>
                <h4 className="font-medium text-gray-900 dark:text-white">Conversation History</h4>
                <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
                  All your chats saved and organized
                </p>
              </div>
            </div>

            <div className="flex items-start space-x-3">
              <div className="flex-shrink-0 w-8 h-8 bg-blue-100 dark:bg-blue-900/20 rounded-lg flex items-center justify-center">
                <span className="text-blue-600 dark:text-blue-400 font-bold">4</span>
              </div>
              <div>
                <h4 className="font-medium text-gray-900 dark:text-white">Dark Mode</h4>
                <p className="text-sm text-gray-600 dark:text-gray-400 mt-1">
                  Easy on the eyes with automatic theme switching
                </p>
              </div>
            </div>
          </div>
        </div>

        {/* FAQ Section */}
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700 p-6">
          <h2 className="text-xl font-bold text-gray-900 dark:text-white mb-6 flex items-center">
            <HelpCircle className="w-6 h-6 mr-2 text-blue-600 dark:text-blue-400" />
            Frequently Asked Questions
          </h2>
          <div className="space-y-6">
            {faqs.map((faq, index) => (
              <div key={index} className="border-b border-gray-200 dark:border-gray-700 pb-6 last:border-0 last:pb-0">
                <h3 className="font-medium text-gray-900 dark:text-white mb-2">
                  {faq.question}
                </h3>
                <p className="text-gray-600 dark:text-gray-400 text-sm leading-relaxed">
                  {faq.answer}
                </p>
              </div>
            ))}
          </div>
        </div>

        {/* Contact Support */}
        <div className="bg-gradient-to-br from-blue-50 to-indigo-50 dark:from-blue-900/20 dark:to-indigo-900/20 border border-blue-200 dark:border-blue-800 rounded-lg p-6">
          <div className="flex items-start space-x-4">
            <Mail className="w-6 h-6 text-blue-600 dark:text-blue-400 flex-shrink-0 mt-1" />
            <div>
              <h3 className="font-medium text-blue-900 dark:text-blue-100 mb-2">
                Still need help?
              </h3>
              <p className="text-sm text-blue-700 dark:text-blue-300 mb-4">
                Can't find the answer you're looking for? Our support team is here to help.
              </p>
              <a
                href="mailto:support@chatengine.com"
                className="inline-flex items-center px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white rounded-lg transition-colors text-sm font-medium"
              >
                Contact Support
              </a>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};
