import { useState, useCallback } from 'react';

// Generic hook for localStorage with TypeScript support
export function useLocalStorage<T>(
  key: string,
  initialValue: T
): [T, (value: T | ((val: T) => T)) => void, () => void] {
  // Get from local storage then parse stored json or return initialValue
  const [storedValue, setStoredValue] = useState<T>(() => {
    try {
      const item = window.localStorage.getItem(key);
      return item ? JSON.parse(item) : initialValue;
    } catch (error) {
      console.warn(`Error reading localStorage key "${key}":`, error);
      return initialValue;
    }
  });

  // Return a wrapped version of useState's setter function that persists the new value to localStorage
  const setValue = useCallback((value: T | ((val: T) => T)) => {
    try {
      // Allow value to be a function so we have the same API as useState
      const valueToStore = value instanceof Function ? value(storedValue) : value;
      
      // Save state
      setStoredValue(valueToStore);
      
      // Save to local storage
      window.localStorage.setItem(key, JSON.stringify(valueToStore));
    } catch (error) {
      console.warn(`Error setting localStorage key "${key}":`, error);
    }
  }, [key, storedValue]);

  // Remove from localStorage
  const removeValue = useCallback(() => {
    try {
      window.localStorage.removeItem(key);
      setStoredValue(initialValue);
    } catch (error) {
      console.warn(`Error removing localStorage key "${key}":`, error);
    }
  }, [key, initialValue]);

  return [storedValue, setValue, removeValue];
}

// Hook for storing user preferences
export function useUserPreferences() {
  const [preferences, setPreferences, clearPreferences] = useLocalStorage('userPreferences', {
    theme: 'system' as 'light' | 'dark' | 'system',
    sidebarCollapsed: false,
    defaultJobType: 'deep_crawl',
    autoRefresh: true,
    refreshInterval: 30, // seconds
    notificationsEnabled: true,
    compactView: false,
  });

  const updatePreference = useCallback(<K extends keyof typeof preferences>(
    key: K,
    value: typeof preferences[K]
  ) => {
    setPreferences(prev => ({ ...prev, [key]: value }));
  }, [setPreferences]);

  return {
    preferences,
    updatePreference,
    clearPreferences,
  };
}

// Hook for storing form drafts
export function useFormDraft<T extends Record<string, any>>(formId: string) {
  const [draft, setDraft, clearDraft] = useLocalStorage<T | null>(`formDraft_${formId}`, null);

  const saveDraft = useCallback((formData: T) => {
    setDraft(formData);
  }, [setDraft]);

  const hasDraft = draft !== null;

  return {
    draft,
    saveDraft,
    clearDraft,
    hasDraft,
  };
}

// Hook for storing recent searches
export function useRecentSearches(maxItems: number = 10) {
  const [searches, setSearches] = useLocalStorage<string[]>('recentSearches', []);

  const addSearch = useCallback((search: string) => {
    if (!search.trim()) return;
    
    setSearches(prev => {
      const filtered = prev.filter(s => s !== search);
      return [search, ...filtered].slice(0, maxItems);
    });
  }, [setSearches, maxItems]);

  const removeSearch = useCallback((search: string) => {
    setSearches(prev => prev.filter(s => s !== search));
  }, [setSearches]);

  const clearSearches = useCallback(() => {
    setSearches([]);
  }, [setSearches]);

  return {
    searches,
    addSearch,
    removeSearch,
    clearSearches,
  };
}

// Hook for storing table/view configurations
export function useViewConfig(viewId: string) {
  const defaultConfig = {
    sortBy: '',
    sortOrder: 'asc' as 'asc' | 'desc',
    filters: {} as Record<string, any>,
    columns: [] as string[],
    pageSize: 20,
  };

  const [config, setConfig] = useLocalStorage(`viewConfig_${viewId}`, defaultConfig);

  const updateConfig = useCallback(<K extends keyof typeof config>(
    key: K,
    value: typeof config[K]
  ) => {
    setConfig(prev => ({ ...prev, [key]: value }));
  }, [setConfig]);

  const resetConfig = useCallback(() => {
    setConfig(defaultConfig);
  }, [setConfig, defaultConfig]);

  return {
    config,
    updateConfig,
    resetConfig,
  };
}

// Hook for caching API responses temporarily
export function useTemporaryCache<T>(key: string, ttlMinutes: number = 5) {
  const [cachedData, setCachedData] = useLocalStorage<{
    data: T | null;
    timestamp: number;
  } | null>(`cache_${key}`, null);

  const isExpired = cachedData 
    ? Date.now() - cachedData.timestamp > ttlMinutes * 60 * 1000
    : true;

  const setCache = useCallback((data: T) => {
    setCachedData({
      data,
      timestamp: Date.now(),
    });
  }, [setCachedData]);

  const clearCache = useCallback(() => {
    setCachedData(null);
  }, [setCachedData]);

  const getData = useCallback((): T | null => {
    if (!cachedData || isExpired) {
      return null;
    }
    return cachedData.data;
  }, [cachedData, isExpired]);

  return {
    data: getData(),
    setCache,
    clearCache,
    isExpired,
  };
}