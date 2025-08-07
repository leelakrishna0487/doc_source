import { STORAGE_KEYS } from '@/utils/constants'

export class StorageService {
  // Generic storage methods
  setItem<T>(key: string, value: T): void {
    try {
      localStorage.setItem(key, JSON.stringify(value))
    } catch (error) {
      console.error('Failed to save to localStorage:', error)
    }
  }

  getItem<T>(key: string): T | null {
    try {
      const item = localStorage.getItem(key)
      return item ? JSON.parse(item) : null
    } catch (error) {
      console.error('Failed to read from localStorage:', error)
      return null
    }
  }

  removeItem(key: string): void {
    try {
      localStorage.removeItem(key)
    } catch (error) {
      console.error('Failed to remove from localStorage:', error)
    }
  }

  clear(): void {
    try {
      localStorage.clear()
    } catch (error) {
      console.error('Failed to clear localStorage:', error)
    }
  }

  // Specific storage methods
  setTheme(theme: 'light' | 'dark' | 'system'): void {
    this.setItem(STORAGE_KEYS.THEME, theme)
  }

  getTheme(): 'light' | 'dark' | 'system' | null {
    return this.getItem<'light' | 'dark' | 'system'>(STORAGE_KEYS.THEME)
  }

  setUserPreferences(preferences: Record<string, unknown>): void {
    this.setItem(STORAGE_KEYS.USER_PREFERENCES, preferences)
  }

  getUserPreferences(): Record<string, unknown> | null {
    return this.getItem<Record<string, unknown>>(STORAGE_KEYS.USER_PREFERENCES)
  }

  setRecentJobs(jobs: string[]): void {
    this.setItem(STORAGE_KEYS.RECENT_JOBS, jobs.slice(0, 10)) // Keep only last 10
  }

  getRecentJobs(): string[] {
    return this.getItem<string[]>(STORAGE_KEYS.RECENT_JOBS) || []
  }

  addRecentJob(jobId: string): void {
    const recent = this.getRecentJobs()
    const updated = [jobId, ...recent.filter(id => id !== jobId)]
    this.setRecentJobs(updated)
  }
}

// Export singleton instance
export const storageService = new StorageService()
