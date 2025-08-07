import { create } from 'zustand';
import { persist, createJSONStorage } from 'zustand/middleware';
import { immer } from 'zustand/middleware/immer';
import type { ExecutionProgress } from '@/types/job';

// Theme type
export type Theme = 'light' | 'dark' | 'system';

// Notification type
export interface Notification {
  id: string;
  type: 'success' | 'error' | 'warning' | 'info';
  title: string;
  message?: string;
  timestamp: number;
  read: boolean;
}

// App state interface
interface AppState {
  // UI State
  sidebarCollapsed: boolean;
  theme: Theme;
  
  // User Preferences
  defaultJobType: string;
  notificationsEnabled: boolean;
  autoRefreshInterval: number; // in seconds
  
  // Real-time Data
  activeExecutions: Map<string, ExecutionProgress>;
  connectionStatus: 'connected' | 'disconnected' | 'connecting';
  
  // Notifications
  notifications: Notification[];
  unreadCount: number;
  
  // Loading States
  globalLoading: boolean;
  loadingStates: Record<string, boolean>;
}

// App actions interface
interface AppActions {
  // UI Actions
  toggleSidebar: () => void;
  setSidebarCollapsed: (collapsed: boolean) => void;
  setTheme: (theme: Theme) => void;
  
  // User Preferences
  setDefaultJobType: (jobType: string) => void;
  setNotificationsEnabled: (enabled: boolean) => void;
  setAutoRefreshInterval: (interval: number) => void;
  
  // Real-time Data Actions
  updateExecutionProgress: (executionId: string, progress: ExecutionProgress) => void;
  removeExecutionProgress: (executionId: string) => void;
  setConnectionStatus: (status: 'connected' | 'disconnected' | 'connecting') => void;
  
  // Notification Actions
  addNotification: (notification: Omit<Notification, 'id' | 'timestamp' | 'read'>) => void;
  markNotificationRead: (id: string) => void;
  markAllNotificationsRead: () => void;
  removeNotification: (id: string) => void;
  clearNotifications: () => void;
  
  // Loading State Actions
  setGlobalLoading: (loading: boolean) => void;
  setLoadingState: (key: string, loading: boolean) => void;
  clearLoadingState: (key: string) => void;
  
  // Reset Actions
  resetAppState: () => void;
}

// Combined store type
type AppStore = AppState & AppActions;

// Initial state
const initialState: AppState = {
  // UI State
  sidebarCollapsed: false,
  theme: 'system',
  
  // User Preferences
  defaultJobType: 'deep_crawl',
  notificationsEnabled: true,
  autoRefreshInterval: 30,
  
  // Real-time Data
  activeExecutions: new Map(),
  connectionStatus: 'disconnected',
  
  // Notifications
  notifications: [],
  unreadCount: 0,
  
  // Loading States
  globalLoading: false,
  loadingStates: {},
};

// Create the store with persistence and immer middleware
export const useAppStore = create<AppStore>()(
  persist(
    immer((set) => ({
      ...initialState,
      
      // UI Actions
      toggleSidebar: () => {
        set((state) => {
          state.sidebarCollapsed = !state.sidebarCollapsed;
        });
      },
      
      setSidebarCollapsed: (collapsed: boolean) => {
        set((state) => {
          state.sidebarCollapsed = collapsed;
        });
      },
      
      setTheme: (theme: Theme) => {
        set((state) => {
          state.theme = theme;
        });
      },
      
      // User Preferences
      setDefaultJobType: (jobType: string) => {
        set((state) => {
          state.defaultJobType = jobType;
        });
      },
      
      setNotificationsEnabled: (enabled: boolean) => {
        set((state) => {
          state.notificationsEnabled = enabled;
        });
      },
      
      setAutoRefreshInterval: (interval: number) => {
        set((state) => {
          state.autoRefreshInterval = interval;
        });
      },
      
      // Real-time Data Actions
      updateExecutionProgress: (executionId: string, progress: ExecutionProgress) => {
        set((state) => {
          state.activeExecutions.set(executionId, progress);
        });
      },
      
      removeExecutionProgress: (executionId: string) => {
        set((state) => {
          state.activeExecutions.delete(executionId);
        });
      },
      
      setConnectionStatus: (status: 'connected' | 'disconnected' | 'connecting') => {
        set((state) => {
          state.connectionStatus = status;
        });
      },
      
      // Notification Actions
      addNotification: (notification: Omit<Notification, 'id' | 'timestamp' | 'read'>) => {
        set((state) => {
          const newNotification: Notification = {
            ...notification,
            id: crypto.randomUUID(),
            timestamp: Date.now(),
            read: false,
          };
          
          state.notifications.unshift(newNotification);
          state.unreadCount += 1;
          
          // Keep only last 50 notifications
          if (state.notifications.length > 50) {
            state.notifications = state.notifications.slice(0, 50);
          }
        });
      },
      
      markNotificationRead: (id: string) => {
        set((state) => {
          const notification = state.notifications.find(n => n.id === id);
          if (notification && !notification.read) {
            notification.read = true;
            state.unreadCount = Math.max(0, state.unreadCount - 1);
          }
        });
      },
      
      markAllNotificationsRead: () => {
        set((state) => {
          state.notifications.forEach(notification => {
            notification.read = true;
          });
          state.unreadCount = 0;
        });
      },
      
      removeNotification: (id: string) => {
        set((state) => {
          const index = state.notifications.findIndex(n => n.id === id);
          if (index !== -1) {
            const notification = state.notifications[index];
            if (!notification.read) {
              state.unreadCount = Math.max(0, state.unreadCount - 1);
            }
            state.notifications.splice(index, 1);
          }
        });
      },
      
      clearNotifications: () => {
        set((state) => {
          state.notifications = [];
          state.unreadCount = 0;
        });
      },
      
      // Loading State Actions
      setGlobalLoading: (loading: boolean) => {
        set((state) => {
          state.globalLoading = loading;
        });
      },
      
      setLoadingState: (key: string, loading: boolean) => {
        set((state) => {
          if (loading) {
            state.loadingStates[key] = true;
          } else {
            delete state.loadingStates[key];
          }
        });
      },
      
      clearLoadingState: (key: string) => {
        set((state) => {
          delete state.loadingStates[key];
        });
      },
      
      // Reset Actions
      resetAppState: () => {
        set(() => ({
          ...initialState,
          activeExecutions: new Map(),
        }));
      },
    })),
    {
      name: 'app-store',
      storage: createJSONStorage(() => localStorage),
      // Only persist user preferences and UI state, not real-time data
      partialize: (state) => ({
        sidebarCollapsed: state.sidebarCollapsed,
        theme: state.theme,
        defaultJobType: state.defaultJobType,
        notificationsEnabled: state.notificationsEnabled,
        autoRefreshInterval: state.autoRefreshInterval,
      }),
    }
  )
);

// Selectors for better performance
export const useTheme = () => useAppStore((state) => state.theme);
export const useSidebarCollapsed = () => useAppStore((state) => state.sidebarCollapsed);
export const useNotifications = () => useAppStore((state) => ({
  notifications: state.notifications,
  unreadCount: state.unreadCount,
}));
export const useConnectionStatus = () => useAppStore((state) => state.connectionStatus);
export const useActiveExecutions = () => useAppStore((state) => state.activeExecutions);
export const useLoadingStates = () => useAppStore((state) => state.loadingStates);