import { create } from 'zustand';
import { persist } from 'zustand/middleware';

interface UIState {
  theme: 'light' | 'dark' | 'auto';
  sidebarOpen: boolean;
  selectedModel: string | null;
  useDualModels: boolean;

  setTheme: (theme: 'light' | 'dark' | 'auto') => void;
  toggleSidebar: () => void;
  setSidebarOpen: (open: boolean) => void;
  setSelectedModel: (model: string | null) => void;
  setUseDualModels: (useDual: boolean) => void;
}

export const useUIStore = create<UIState>()(
  persist(
    (set) => ({
      theme: 'auto',
      sidebarOpen: true,
      selectedModel: null,
      useDualModels: false, // Disabled by default - use intelligent single model selection

      setTheme: (theme) => set({ theme }),

      toggleSidebar: () => set((state) => ({ sidebarOpen: !state.sidebarOpen })),

      setSidebarOpen: (open) => set({ sidebarOpen: open }),

      setSelectedModel: (model) => set({ selectedModel: model }),

      setUseDualModels: (useDual) => set({ useDualModels: useDual }),
    }),
    {
      name: 'ui-storage',
    }
  )
);
