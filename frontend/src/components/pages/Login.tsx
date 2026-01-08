import { useState } from 'react';
import { useNavigate, Link } from 'react-router-dom';
import { useAuthStore } from '../../stores/authStore';
import { apiClient } from '../../api/client';
import { ChatEngineLogo } from '../atoms/ChatEngineLogo';
import toast from 'react-hot-toast';

export const Login: React.FC = () => {
  const navigate = useNavigate();
  const { setUser } = useAuthStore();
  const [isLoggingIn, setIsLoggingIn] = useState(false);
  const [formData, setFormData] = useState({
    email: '',
    password: '',
  });

  const handleLogin = async (e: React.FormEvent) => {
    e.preventDefault();
    setIsLoggingIn(true);
    try {
      await apiClient.login(formData);
      const profile = await apiClient.getUserProfile();
      setUser(profile);
      toast.success('Successfully logged in!');
      navigate('/chat', { replace: true });
    } catch (error: any) {
      console.error('Login failed:', error);
      const errorMessage = error?.response?.data?.detail || 'Login failed. Please try again.';
      toast.error(errorMessage);
    } finally {
      setIsLoggingIn(false);
    }
  };

  const handleDemoLogin = async () => {
    setIsLoggingIn(true);
    try {
      await apiClient.login({
        email: 'demo@example.com',
        password: 'demopassword',
      });
      const profile = await apiClient.getUserProfile();
      setUser(profile);
      toast.success('Successfully logged in!');
      navigate('/chat', { replace: true });
    } catch (error: any) {
      console.error('Login failed:', error);
      const errorMessage = error?.response?.data?.detail || 'Login failed. Please try again.';
      toast.error(errorMessage);
    } finally {
      setIsLoggingIn(false);
    }
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gray-50 dark:bg-gray-900">
      <div className="max-w-md w-full space-y-8 p-8">
        <div className="text-center">
          <div className="flex justify-center mb-4">
            <ChatEngineLogo size={64} />
          </div>
          <h1 className="text-4xl font-bold text-gray-900 dark:text-white mb-2">
            Chat Engine
          </h1>
          <p className="text-gray-600 dark:text-gray-400">
            Advanced Multi-Model AI Chat
          </p>
        </div>

        <div className="bg-white dark:bg-gray-800 rounded-lg shadow-lg p-6">
          <h2 className="text-2xl font-bold text-gray-900 dark:text-white mb-6">
            Sign In
          </h2>

          <form onSubmit={handleLogin} className="space-y-4">
            <div>
              <label
                htmlFor="email"
                className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
              >
                Email
              </label>
              <input
                id="email"
                type="email"
                required
                value={formData.email}
                onChange={(e) => setFormData({ ...formData, email: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600
                         rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500
                         bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                placeholder="you@example.com"
              />
            </div>

            <div>
              <label
                htmlFor="password"
                className="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1"
              >
                Password
              </label>
              <input
                id="password"
                type="password"
                required
                value={formData.password}
                onChange={(e) => setFormData({ ...formData, password: e.target.value })}
                className="w-full px-3 py-2 border border-gray-300 dark:border-gray-600
                         rounded-lg focus:outline-none focus:ring-2 focus:ring-blue-500
                         bg-white dark:bg-gray-700 text-gray-900 dark:text-white"
                placeholder="••••••••"
              />
            </div>

            <button
              type="submit"
              disabled={isLoggingIn}
              className="w-full px-4 py-2 bg-blue-600 hover:bg-blue-700
                       text-white rounded-lg transition-colors disabled:bg-gray-400
                       disabled:cursor-not-allowed font-medium"
            >
              {isLoggingIn ? 'Signing in...' : 'Sign In'}
            </button>
          </form>

          <div className="mt-4">
            <button
              onClick={handleDemoLogin}
              disabled={isLoggingIn}
              className="w-full px-4 py-2 bg-gray-600 hover:bg-gray-700
                       text-white rounded-lg transition-colors disabled:bg-gray-400
                       disabled:cursor-not-allowed font-medium"
            >
              Demo Login
            </button>
          </div>

          <p className="text-xs text-gray-500 dark:text-gray-400 mt-3 text-center">
            Demo credentials: demo@example.com / demopassword
          </p>

          <div className="mt-6 text-center">
            <p className="text-sm text-gray-600 dark:text-gray-400">
              Don't have an account?{' '}
              <Link
                to="/register"
                className="text-blue-600 dark:text-blue-400 hover:underline font-medium"
              >
                Register here
              </Link>
            </p>
          </div>
        </div>
      </div>
    </div>
  );
};
