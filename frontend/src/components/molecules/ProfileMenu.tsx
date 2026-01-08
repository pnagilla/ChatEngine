import React, { useState, useRef, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import { User, Settings, HelpCircle, LogOut, ChevronUp, LogIn, UserPlus } from 'lucide-react';
import { useAuthStore } from '../../stores/authStore';
import { apiClient } from '../../api/client';

export const ProfileMenu: React.FC = () => {
  const navigate = useNavigate();
  const { user, isGuest, logout } = useAuthStore();
  const [isOpen, setIsOpen] = useState(false);
  const menuRef = useRef<HTMLDivElement>(null);

  // Close menu when clicking outside
  useEffect(() => {
    const handleClickOutside = (event: MouseEvent) => {
      if (menuRef.current && !menuRef.current.contains(event.target as Node)) {
        setIsOpen(false);
      }
    };

    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, []);

  const handleLogout = async () => {
    try {
      if (!isGuest) {
        await apiClient.logout();
      }
    } catch (error) {
      console.error('Logout error:', error);
    } finally {
      logout();
      // Navigate to home page for guests, chat for authenticated users
      navigate(isGuest ? '/' : '/chat');
    }
  };

  const getUserInitials = () => {
    if (isGuest) return 'G';
    if (user?.full_name) {
      const names = user.full_name.split(' ');
      if (names.length >= 2) {
        return `${names[0][0]}${names[names.length - 1][0]}`.toUpperCase();
      }
      return user.full_name[0].toUpperCase();
    }
    return user?.email?.[0].toUpperCase() || 'U';
  };

  const getUserDisplayName = () => {
    if (isGuest) return 'Guest User';
    return user?.full_name || user?.email || 'User';
  };

  return (
    <div className="relative" ref={menuRef}>
      {/* Profile Button */}
      <button
        onClick={() => setIsOpen(!isOpen)}
        className="w-full flex items-center justify-between px-3 py-2 rounded-lg hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors group"
      >
        <div className="flex items-center space-x-3 min-w-0 flex-1">
          {/* Avatar */}
          <div className="flex-shrink-0 w-8 h-8 rounded-full bg-gradient-to-br from-blue-500 to-indigo-600 flex items-center justify-center text-white font-semibold text-sm">
            {getUserInitials()}
          </div>

          {/* User Info */}
          <div className="min-w-0 flex-1 text-left">
            <p className="text-sm font-medium text-gray-900 dark:text-white truncate">
              {getUserDisplayName()}
            </p>
            {!isGuest && user?.email && (
              <p className="text-xs text-gray-500 dark:text-gray-400 truncate">
                {user.email}
              </p>
            )}
          </div>
        </div>

        {/* Chevron Icon */}
        <ChevronUp
          className={`w-4 h-4 text-gray-500 dark:text-gray-400 transition-transform flex-shrink-0 ${
            isOpen ? 'rotate-180' : ''
          }`}
        />
      </button>

      {/* Dropdown Menu */}
      {isOpen && (
        <div className="absolute bottom-full left-0 right-0 mb-2 bg-white dark:bg-gray-800 rounded-lg shadow-lg border border-gray-200 dark:border-gray-700 overflow-hidden">
          <div className="py-1">
            {isGuest ? (
              <>
                {/* Sign In */}
                <button
                  onClick={() => {
                    setIsOpen(false);
                    navigate('/login');
                  }}
                  className="w-full flex items-center px-4 py-2.5 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
                >
                  <LogIn className="w-4 h-4 mr-3" />
                  Sign In
                </button>

                {/* Sign Up */}
                <button
                  onClick={() => {
                    setIsOpen(false);
                    navigate('/register');
                  }}
                  className="w-full flex items-center px-4 py-2.5 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
                >
                  <UserPlus className="w-4 h-4 mr-3" />
                  Sign Up
                </button>

                {/* Divider */}
                <div className="my-1 border-t border-gray-200 dark:border-gray-700"></div>
              </>
            ) : (
              <>
                {/* Profile */}
                <button
                  onClick={() => {
                    setIsOpen(false);
                    navigate('/profile');
                  }}
                  className="w-full flex items-center px-4 py-2.5 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
                >
                  <User className="w-4 h-4 mr-3" />
                  Profile
                </button>

                {/* Settings */}
                <button
                  onClick={() => {
                    setIsOpen(false);
                    navigate('/settings');
                  }}
                  className="w-full flex items-center px-4 py-2.5 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
                >
                  <Settings className="w-4 h-4 mr-3" />
                  Settings
                </button>

                {/* Divider */}
                <div className="my-1 border-t border-gray-200 dark:border-gray-700"></div>
              </>
            )}

            {/* Help */}
            <button
              onClick={() => {
                setIsOpen(false);
                navigate('/help');
              }}
              className="w-full flex items-center px-4 py-2.5 text-sm text-gray-700 dark:text-gray-300 hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
            >
              <HelpCircle className="w-4 h-4 mr-3" />
              Help & Support
            </button>

            {isGuest && (
              <>
                {/* Divider */}
                <div className="my-1 border-t border-gray-200 dark:border-gray-700"></div>

                {/* Exit Guest Mode */}
                <button
                  onClick={() => {
                    setIsOpen(false);
                    handleLogout();
                  }}
                  className="w-full flex items-center px-4 py-2.5 text-sm text-gray-600 dark:text-gray-400 hover:bg-gray-100 dark:hover:bg-gray-700 transition-colors"
                >
                  <LogOut className="w-4 h-4 mr-3" />
                  Return to Home
                </button>
              </>
            )}

            {!isGuest && (
              <>
                {/* Divider */}
                <div className="my-1 border-t border-gray-200 dark:border-gray-700"></div>

                {/* Logout */}
                <button
                  onClick={() => {
                    setIsOpen(false);
                    handleLogout();
                  }}
                  className="w-full flex items-center px-4 py-2.5 text-sm text-red-600 dark:text-red-400 hover:bg-red-50 dark:hover:bg-red-900/20 transition-colors"
                >
                  <LogOut className="w-4 h-4 mr-3" />
                  Log out
                </button>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  );
};
