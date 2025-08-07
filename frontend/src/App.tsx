import { ReactQueryProvider } from '@/lib/react-query'
import { useAppStore } from '@/store/app-store'
import { useWebSocket } from '@/hooks/useWebSocket'
import { useEffect } from 'react'
import {
  BrowserRouter as Router,
  Routes,
  Route,
  Navigate,
} from 'react-router-dom'
import { ErrorBoundary } from '@/components/ui/ErrorBoundary'
import { ToastProvider } from '@/components/ui/Toast'
import Dashboard from './pages/Dashboard/Dashboard'
import CreateJob from './pages/CreateJob/CreateJob'

import React from 'react'
const EditJobWizardLazy = React.lazy(() => import('./pages/CreateJob/EditJob'))
import ListJobs from './pages/CreateJob/ListJobs'
import JobDetails from './pages/CreateJob/JobDetails' // new location
import Analytics from './pages/Analytics/Analytics'
import Settings from './pages/Settings/Settings'

// DocIQ™ Pages
import FinancialDocuments from './pages/DocIQ/Financial/FinancialDocuments'
import HealthcareDocuments from './pages/DocIQ/Healthcare/HealthcareDocuments'
import InsuranceDocuments from './pages/DocIQ/Insurance/InsuranceDocuments'
import ContractDocuments from './pages/DocIQ/Contract/ContractDocuments'
import LegalDocuments from './pages/DocIQ/Legal/LegalDocuments'

function AppContent() {
  const theme = useAppStore((state) => state.theme)
  
  // Initialize WebSocket connections for system-wide events
  useWebSocket({
    enableSystem: true,
    enableNotifications: true,
    enableJobStatus: true,
  })

  useEffect(() => {
    // Apply theme to document
    const root = document.documentElement
    if (theme === 'dark') {
      root.classList.add('dark')
    } else if (theme === 'light') {
      root.classList.remove('dark')
    } else {
      // System theme
      const mediaQuery = window.matchMedia('(prefers-color-scheme: dark)')
      const applySystemTheme = () => {
        if (mediaQuery.matches) {
          root.classList.add('dark')
        } else {
          root.classList.remove('dark')
        }
      }
      
      applySystemTheme()
      mediaQuery.addEventListener('change', applySystemTheme)
      
      return () => {
        mediaQuery.removeEventListener('change', applySystemTheme)
      }
    }
  }, [theme])

  return (
    <ErrorBoundary>
      <ToastProvider>
        <Router>
          <Routes>
            <Route path="/" element={<Navigate to="/dashboard" replace />} />
            <Route path="/dashboard" element={<Dashboard />} />
            <Route path="/create-job" element={<CreateJob />} />
            <Route path="/create-job/list" element={<ListJobs />} />
            <Route path="/create-job/details/:jobId" element={<JobDetails />} />
            <Route path="/create-job/edit/:jobId" element={<React.Suspense fallback={<div>Loading...</div>}>
              <EditJobWizardLazy />
            </React.Suspense>} />

            <Route path="/analytics" element={<Analytics />} />
            <Route path="/settings" element={<Settings />} />
            
            {/* DocIQ™ Routes */}
            <Route path="/dociq/financial" element={<FinancialDocuments />} />
            <Route path="/dociq/healthcare" element={<HealthcareDocuments />} />
            <Route path="/dociq/insurance" element={<InsuranceDocuments />} />
            <Route path="/dociq/contract" element={<ContractDocuments />} />
            <Route path="/dociq/legal" element={<LegalDocuments />} />
          </Routes>
        </Router>
      </ToastProvider>
    </ErrorBoundary>
  )
}

function App() {
  return (
    <ReactQueryProvider>
      <AppContent />
    </ReactQueryProvider>
  )
}

export default App
