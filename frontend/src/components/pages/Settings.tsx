import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { ArrowLeft, Save, Sun, Moon, Monitor } from 'lucide-react';
import { useAuthStore } from '../../stores/authStore';
import { useUIStore } from '../../stores/uiStore';
import { apiClient } from '../../api/client';
import toast from 'react-hot-toast';

export const Settings: React.FC = () => {
  const navigate = useNavigate();
  const { user } = useAuthStore();
  const { theme, setTheme, useDualModels, setUseDualModels } = useUIStore();
  const [loading, setLoading] = useState(false);
  const [preferences, setPreferences] = useState({
    theme: theme,
    use_dual_models: useDualModels,
    default_model: 'llama-3.3-70b-versatile',
  });

  useEffect(() => {
    // Load current preferences from user profile
    if (user?.preferences) {
      setPreferences({
        theme: user.preferences.theme || theme,
        use_dual_models: user.preferences.use_dual_models ?? useDualModels,
        default_model: user.preferences.default_model || 'llama-3.3-70b-versatile',
      });
    }
  }, [user, theme, useDualModels]);

  const handleSave = async () => {
    setLoading(true);
    try {
      // Update local UI state
      setTheme(preferences.theme);
      setUseDualModels(preferences.use_dual_models);

      // Save to backend
      await apiClient.updateUserProfile({
        preferences: {
          theme: preferences.theme,
          use_dual_models: preferences.use_dual_models,
          default_model: preferences.default_model,
        },
      });

      toast.success('Settings saved successfully!');
    } catch (error: any) {
      console.error('Failed to save settings:', error);
      toast.error('Failed to save settings');
    } finally {
      setLoading(false);
    }
  };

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
            <h1 className="text-2xl font-bold text-gray-900 dark:text-white">
              Settings
            </h1>
          </div>
        </div>
      </div>

      {/* Content */}
      <div className="max-w-4xl mx-auto px-4 py-8">
        <div className="bg-white dark:bg-gray-800 rounded-lg shadow-sm border border-gray-200 dark:border-gray-700">
          <div className="p-6 space-y-6">
            {/* Theme Setting */}
            <div>
              <h3 className="text-lg font-medium text-gray-900 dark:text-white mb-4">
                Appearance
              </h3>
              <div className="space-y-3">
                <label className="block text-sm font-medium text-gray-700 dark:text-gray-300">
                  Theme
                </label>
                <div className="grid grid-cols-3 gap-3">
                  {/* Light Theme */}
                  <button
                    onClick={() => setPreferences({ ...preferences, theme: 'light' })}
                    className={`flex flex-col items-center p-4 border-2 rounded-lg transition-all ${
                      preferences.theme === 'light'
                        ? 'border-blue-500 bg-blue-50 dark:bg-blue-900/20'
                        : 'border-gray-200 dark:border-gray-700 hover:border-gray-300 dark:hover:border-gray-600'
                    }`}
                  >
                    <Sun className="w-6 h-6 mb-2 text-yellow-500" />
                    <span className="text-sm font-medium text-gray-900 dark:text-white">
                      Light
                    </span>
                  </button>

                  {/* Dark Theme */}
                  <button
                    onClick={() => setPreferences({ ...preferences, theme: 'dark' })}
                    className={`flex flex-col items-center p-4 border-2 rounded-lg transition-all ${
                      preferences.theme === 'dark'
                        ? 'border-blue-500 bg-blue-50 dark:bg-blue-900/20'
                        : 'border-gray-200 dark:border-gray-700 hover:border-gray-300 dark:hover:border-gray-600'
                    }`}
                  >
                    <Moon className="w-6 h-6 mb-2 text-indigo-500" />
                    <span className="text-sm font-medium text-gray-900 dark:text-white">
                      Dark
                    </span>
                  </button>

                  {/* Auto Theme */}
                  <button
                    onClick={() => setPreferences({ ...preferences, theme: 'auto' })}
                    className={`flex flex-col items-center p-4 border-2 rounded-lg transition-all ${
                      preferences.theme === 'auto'
                        ? 'border-blue-500 bg-blue-50 dark:bg-blue-900/20'
                        : 'border-gray-200 dark:border-gray-700 hover:border-gray-300 dark:hover:border-gray-600'
                    }`}
                  >
                    <Monitor className="w-6 h-6 mb-2 text-gray-500" />
                    <span className="text-sm font-medium text-gray-900 dark:text-white">
                      System
                    </span>
                  </button>
                </div>
              </div>
            </div>

            {/* Divider */}
            <div className="border-t border-gray-200 dark:border-gray-700"></div>

            {/* Model Settings */}
            <div>
              <h3 className="text-lg font-medium text-gray-900 dark:text-white mb-4">
                AI Model Settings
              </h3>

              {/* Intelligent Model Selection */}
              <div className="space-y-4">
                <div className="flex items-start">
                  <div className="flex items-center h-5">
                    <input
                      id="dual-models"
                      type="checkbox"
                      checked={preferences.use_dual_models}
                      onChange={(e) =>
                        setPreferences({ ...preferences, use_dual_models: e.target.checked })
                      }
                      className="h-4 w-4 text-blue-600 focus:ring-blue-500 border-gray-300 rounded"
                    />
                  </div>
                  <div className="ml-3">
                    <label
                      htmlFor="dual-models"
                      className="font-medium text-gray-900 dark:text-white"
                    >
                      Enable Intelligent Model Selection
                    </label>
                    <p className="text-sm text-gray-500 dark:text-gray-400 mt-1">
                      Automatically selects the best model for each query by comparing responses from
                      multiple models. Shows which model was selected and why.
                    </p>
                  </div>
                </div>

                {/* Default Model */}
                <div>
                  <label className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-2">
                    Default Model
                  </label>
                  <select
                    value={preferences.default_model}
                    onChange={(e) =>
                      setPreferences({ ...preferences, default_model: e.target.value })
                    }
                    className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600 rounded-lg
                             focus:outline-none focus:ring-2 focus:ring-blue-500
                             bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                    disabled={preferences.use_dual_models}
                  >
                    <option value="llama-3.3-70b-versatile">Llama 3.3 70B (Powerful)</option>
                    <option value="llama-3.1-8b-instant">Llama 3.1 8B (Fast)</option>
                  </select>
                  {preferences.use_dual_models && (
                    <p className="text-xs text-gray-500 dark:text-gray-400 mt-1">
                      Disabled when intelligent model selection is enabled
                    </p>
                  )}
                </div>
              </div>
            </div>

            {/* Save Button */}
            <div className="pt-4 flex justify-end">
              <button
                onClick={handleSave}
                disabled={loading}
                className="flex items-center space-x-2 px-6 py-2.5 bg-blue-600 hover:bg-blue-700
                         text-white rounded-lg transition-colors disabled:opacity-50 disabled:cursor-not-allowed"
              >
                <Save className="w-4 h-4" />
                <span>{loading ? 'Saving...' : 'Save Changes'}</span>
              </button>
            </div>
          </div>
        </div>

        {/* Info Cards */}
        <div className="mt-6 grid grid-cols-1 md:grid-cols-2 gap-4">
          <div className="bg-blue-50 dark:bg-blue-900/20 border border-blue-200 dark:border-blue-800 rounded-lg p-4">
            <h4 className="font-medium text-blue-900 dark:text-blue-100 mb-2">
              💡 Intelligent Selection
            </h4>
            <p className="text-sm text-blue-700 dark:text-blue-300">
              When enabled, the system queries multiple AI models and automatically selects the best response based on quality, structure, and relevance.
            </p>
          </div>

          <div className="bg-green-50 dark:bg-green-900/20 border border-green-200 dark:border-green-800 rounded-lg p-4">
            <h4 className="font-medium text-green-900 dark:text-green-100 mb-2">
              ⚡ Performance
            </h4>
            <p className="text-sm text-green-700 dark:text-green-300">
              Intelligent selection may take slightly longer as it evaluates multiple responses, but provides the highest quality answers.
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
