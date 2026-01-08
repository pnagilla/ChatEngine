import { create } from 'zustand';
import { persist } from 'zustand/middleware';
import type { User } from '../types';
import { useChatStore } from './chatStore';

interface AuthState {
  user: User | null;
  isAuthenticated: boolean;
  isGuest: boolean;
  isLoading: boolean;
  setUser: (user: User | null) => void;
  setLoading: (loading: boolean) => void;
  setGuestMode: (isGuest: boolean) => void;
  logout: () => void;
}

export const useAuthStore = create<AuthState>()(
  persist(
    (set) => ({
      user: null,
      isAuthenticated: false,
      isGuest: false,
      isLoading: false,

      setUser: (user) =>
        set({
          user,
          isAuthenticated: !!user,
          isGuest: false, // Clear guest mode when logging in
        }),

      setLoading: (loading) =>
        set({
          isLoading: loading,
        }),

      setGuestMode: (isGuest) => {
        // When entering guest mode, clear any authenticated user data
        set({
          isGuest,
          isAuthenticated: false, // Guest is not authenticated
          user: null, // No user in guest mode
        });

        // If entering guest mode, clear ALL storage and chat state
        if (isGuest) {
          localStorage.removeItem('auth-storage');
          localStorage.removeItem('ui-storage');
          sessionStorage.clear();

          // Clear all chat data from Zustand store
          useChatStore.getState().clearAll();
        }
      },

      logout: () => {
        set({
          user: null,
          isAuthenticated: false,
          isGuest: false, // Clear guest mode on logout
        });

        // Clear all storage and chat state on logout
        localStorage.removeItem('auth-storage');
        sessionStorage.removeItem('auth-storage');

        // Clear all chat data from Zustand store
        useChatStore.getState().clearAll();
      },
    }),
    {
      name: 'auth-storage',
      partialize: (state) => ({
        user: state.user,
        isAuthenticated: state.isAuthenticated,
        isGuest: state.isGuest, // Persist guest mode flag
      }),
      storage: {
        getItem: (name) => {
          // Try sessionStorage first (for guest mode)
          const sessionStr = sessionStorage.getItem(name);
          if (sessionStr) {
            try {
              const sessionData = JSON.parse(sessionStr);
              // If guest mode is active, use sessionStorage
              if (sessionData.state?.isGuest) {
                return sessionData;
              }
            } catch (e) {
              // Invalid JSON, continue to localStorage
            }
          }

          // Otherwise use localStorage (for authenticated users)
          const str = localStorage.getItem(name);
          if (str) {
            try {
              return JSON.parse(str);
            } catch (e) {
              return null;
            }
          }
          return null;
        },
        setItem: (name, value) => {
          const valueStr = JSON.stringify(value);
          // Check if this is guest mode
          if (typeof value === 'object' && value !== null && 'state' in value) {
            const stateData = value as { state?: { isGuest?: boolean } };
            if (stateData.state?.isGuest) {
              // Save to sessionStorage for guest mode
              sessionStorage.setItem(name, valueStr);
              // Don't save guest mode to localStorage
              return;
            }
          }
          // Otherwise save to localStorage (for authenticated users)
          localStorage.setItem(name, valueStr);
          // Clear sessionStorage when switching to authenticated mode
          sessionStorage.removeItem(name);
        },
        removeItem: (name) => {
          localStorage.removeItem(name);
          sessionStorage.removeItem(name);
        },
      },
    }
  )
);
