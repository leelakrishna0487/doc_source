import React, { useState } from 'react'
import { Link, useLocation } from 'react-router-dom'
import { cn } from '@/utils/utils'
import { useAppStore } from '@/store/app-store'

interface AppLayoutProps {
  children: React.ReactNode
}

interface NavItem {
  href: string
  label: string
  icon: string
}

const navItems: NavItem[] = [
  { href: '/dashboard', label: 'Dashboard', icon: '📊' },
  { href: '/create-job', label: 'Create Job', icon: '➕' },
  { href: '/analytics', label: 'Analytics', icon: '📈' },
  { href: '/settings', label: 'Settings', icon: '⚙️' },
]

export const AppLayout: React.FC<AppLayoutProps> = ({ children }) => {
  const [sidebarOpen, setSidebarOpen] = useState(false)
  const location = useLocation()
  const { theme, setTheme } = useAppStore()

  const toggleTheme = () => {
    const newTheme = theme === 'dark' ? 'light' : theme === 'light' ? 'system' : 'dark'
    setTheme(newTheme)
  }

  const getThemeIcon = () => {
    switch (theme) {
      case 'dark': return '🌙'
      case 'light': return '☀️'
      default: return '💻'
    }
  }

  return (
    <div className="flex min-h-screen bg-background text-foreground">
      {/* Mobile sidebar overlay */}
      {sidebarOpen && (
        <div 
          className="fixed inset-0 bg-black/50 z-40 md:hidden"
          onClick={() => setSidebarOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside className={cn(
        'w-64 bg-card border-r border-border flex flex-col transition-transform duration-200 ease-in-out z-50',
        'md:translate-x-0 md:static md:z-auto',
        sidebarOpen ? 'translate-x-0 fixed inset-y-0' : '-translate-x-full fixed inset-y-0'
      )}>
        <div className="h-16 flex items-center justify-between px-4 font-bold text-lg border-b border-border">
          <span>Document Sourcing</span>
          <button
            onClick={() => setSidebarOpen(false)}
            className="md:hidden p-1 hover:bg-accent rounded"
          >
            ✕
          </button>
        </div>
        
        <nav className="flex-1 p-4">
          <ul className="space-y-2">
            {navItems.map((item) => {
              const isActive = location.pathname === item.href
              return (
                <li key={item.href}>
                  <Link
                    to={item.href}
                    className={cn(
                      'flex items-center gap-3 px-3 py-2 rounded transition-colors',
                      isActive 
                        ? 'bg-accent text-accent-foreground' 
                        : 'hover:bg-accent/50'
                    )}
                    onClick={() => setSidebarOpen(false)}
                  >
                    <span className="text-lg">{item.icon}</span>
                    {item.label}
                  </Link>
                </li>
              )
            })}
          </ul>
        </nav>

        {/* Sidebar footer */}
        <div className="p-4 border-t border-border">
          <button
            onClick={toggleTheme}
            className="flex items-center gap-2 w-full px-3 py-2 text-sm hover:bg-accent rounded transition-colors"
          >
            <span>{getThemeIcon()}</span>
            Theme: {theme}
          </button>
        </div>
      </aside>

      {/* Main content */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Header */}
        <header className="h-16 bg-card border-b border-border flex items-center px-4 justify-between">
          <div className="flex items-center gap-4">
            <button
              onClick={() => setSidebarOpen(true)}
              className="md:hidden p-2 hover:bg-accent rounded"
            >
              ☰
            </button>
            <h1 className="font-semibold text-xl truncate">
              Document Sourcing Platform
            </h1>
          </div>
          
          <div className="flex items-center gap-2">
            {/* Connection status indicator */}
            <div className="flex items-center gap-2 text-sm text-muted-foreground">
              <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse" />
              Connected
            </div>
            
            {/* User menu placeholder */}
            <div className="w-8 h-8 bg-accent rounded-full flex items-center justify-center">
              👤
            </div>
          </div>
        </header>

        <main className="flex-1 p-4 overflow-auto">
          {children}
        </main>
      </div>
    </div>
  )
}
