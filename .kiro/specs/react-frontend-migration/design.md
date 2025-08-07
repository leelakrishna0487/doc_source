# Design Document

## Overview

This design outlines the migration from the current Streamlit-based frontend to a modern React application using TypeScript, Tailwind CSS, and shadcn/ui components. The new frontend will provide a more responsive, scalable, and maintainable user interface while preserving all existing functionality and integrating seamlessly with the current FastAPI backend.

## Architecture

### High-Level Architecture

```mermaid
graph TB
    subgraph "Frontend (React)"
        A[React App] --> B[Pages]
        A --> C[Components]
        A --> D[Services]
        A --> E[State Management]
        
        B --> B1[Dashboard]
        B --> B2[Create Job]
        B --> B3[Job Details]
        B --> B4[Analytics]
        B --> B5[Settings]
        
        C --> C1[UI Components]
        C --> C2[Job Components]
        C --> C3[Form Components]
        C --> C4[Chart Components]
        
        D --> D1[API Service]
        D --> D2[WebSocket Service]
        D --> D3[Storage Service]
        
        E --> E1[React Query]
        E --> E2[Zustand Store]
    end
    
    subgraph "Backend (FastAPI)"
        F[FastAPI Server] --> G[API Endpoints]
        F --> H[WebSocket Endpoints]
        F --> I[Database]
        
        G --> G1[/api/jobs]
        G --> G2[/api/crawl]
        G --> G3[/api/extraction]
    end
    
    A --> F
    D1 --> G
    D2 --> H
```

### Technology Stack

- **Framework**: React 18 with TypeScript
- **Build Tool**: Vite for fast development and optimized builds
- **Styling**: Tailwind CSS for utility-first styling
- **UI Components**: shadcn/ui for consistent, accessible components
- **State Management**: 
  - React Query (TanStack Query) for server state
  - Zustand for client state
- **Routing**: React Router v6
- **Forms**: React Hook Form with Zod validation
- **Charts**: Recharts for data visualization
- **HTTP Client**: Axios with interceptors
- **WebSocket**: Native WebSocket API with reconnection logic
- **Testing**: Vitest + React Testing Library
- **Linting**: ESLint + Prettier

### Project Structure

```
frontend/
├── public/
│   ├── index.html
│   └── favicon.ico
├── src/
│   ├── components/           # Reusable UI components
│   │   ├── ui/              # shadcn/ui components
│   │   ├── forms/           # Form-specific components
│   │   ├── charts/          # Chart components
│   │   └── layout/          # Layout components
│   ├── pages/               # Page components
│   │   ├── Dashboard/
│   │   ├── CreateJob/
│   │   ├── JobDetails/
│   │   ├── Analytics/
│   │   └── Settings/
│   ├── services/            # API and external services
│   │   ├── api.ts
│   │   ├── websocket.ts
│   │   └── storage.ts
│   ├── hooks/               # Custom React hooks
│   ├── store/               # State management
│   ├── types/               # TypeScript type definitions
│   ├── utils/               # Utility functions
│   ├── lib/                 # Third-party library configurations
│   └── App.tsx
├── package.json
├── vite.config.ts
├── tailwind.config.js
├── tsconfig.json
└── components.json          # shadcn/ui configuration
```

## Components and Interfaces

### Core Components

#### 1. Layout Components

**AppLayout**
- Main application shell with navigation
- Responsive sidebar and header
- Theme provider integration
- Error boundary wrapper

**Sidebar**
- Navigation menu with active state
- Quick stats display
- System status indicators
- Collapsible on mobile

**Header**
- User profile and settings
- Global search functionality
- Notifications dropdown
- Theme toggle

#### 2. Page Components

**Dashboard**
- Job statistics overview
- Recent jobs list
- Quick action buttons
- Real-time status updates

**CreateJob**
- Multi-step job creation form
- AI configuration generator
- Real-time validation
- Configuration preview

**JobDetails**
- Comprehensive job information
- Execution history with charts
- Real-time progress tracking
- Job management actions

**Analytics**
- Performance metrics dashboard
- Interactive charts and graphs
- Filtering and date range selection
- Export functionality

**Settings**
- System configuration forms
- User preferences
- API key management
- Notification settings

#### 3. UI Components (shadcn/ui based)

**JobCard**
- Job information display
- Status indicators
- Action buttons
- Progress visualization

**StatusBadge**
- Color-coded status display
- Icon integration
- Tooltip support

**MetricCard**
- Key performance indicators
- Trend visualization
- Comparison values

**DataTable**
- Sortable columns
- Filtering capabilities
- Pagination
- Row selection

**FormComponents**
- Input fields with validation
- Select dropdowns
- Multi-select components
- File upload areas

### API Integration Layer

#### API Service Structure

```typescript
// services/api.ts
class ApiService {
  private client: AxiosInstance;
  
  constructor() {
    this.client = axios.create({
      baseURL: process.env.VITE_API_BASE_URL,
      timeout: 30000,
    });
    
    this.setupInterceptors();
  }
  
  // Job management
  async getJobs(filters?: JobFilters): Promise<Job[]>
  async getJob(id: string): Promise<Job>
  async createJob(config: JobConfig): Promise<Job>
  async updateJob(id: string, config: JobConfig): Promise<Job>
  async deleteJob(id: string): Promise<void>
  async runJob(id: string): Promise<JobExecution>
  
  // Execution management
  async getExecutions(jobId: string): Promise<JobExecution[]>
  async getExecution(id: string): Promise<JobExecution>
  async stopExecution(id: string): Promise<void>
  
  // Configuration generation
  async generateConfig(request: ConfigGenerationRequest): Promise<GeneratedConfig>
  
  // Analytics
  async getJobAnalytics(jobId: string, dateRange: DateRange): Promise<JobAnalytics>
  async getSystemAnalytics(dateRange: DateRange): Promise<SystemAnalytics>
}
```

#### WebSocket Service

```typescript
// services/websocket.ts
class WebSocketService {
  private ws: WebSocket | null = null;
  private reconnectAttempts = 0;
  private maxReconnectAttempts = 5;
  
  connect(): void
  disconnect(): void
  subscribe(channel: string, callback: (data: any) => void): void
  unsubscribe(channel: string): void
  
  // Job-specific subscriptions
  subscribeToJob(jobId: string, callback: (update: JobUpdate) => void): void
  subscribeToExecution(executionId: string, callback: (progress: ExecutionProgress) => void): void
}
```

### State Management

#### React Query Configuration

```typescript
// lib/react-query.ts
const queryClient = new QueryClient({
  defaultOptions: {
    queries: {
      staleTime: 5 * 60 * 1000, // 5 minutes
      cacheTime: 10 * 60 * 1000, // 10 minutes
      retry: 3,
      refetchOnWindowFocus: false,
    },
  },
});

// Custom hooks for data fetching
export const useJobs = (filters?: JobFilters) => {
  return useQuery({
    queryKey: ['jobs', filters],
    queryFn: () => apiService.getJobs(filters),
  });
};

export const useJob = (id: string) => {
  return useQuery({
    queryKey: ['job', id],
    queryFn: () => apiService.getJob(id),
    enabled: !!id,
  });
};
```

#### Zustand Store

```typescript
// store/app-store.ts
interface AppState {
  // UI state
  sidebarCollapsed: boolean;
  theme: 'light' | 'dark';
  
  // User preferences
  defaultJobType: string;
  notificationsEnabled: boolean;
  
  // Real-time data
  activeExecutions: Map<string, ExecutionProgress>;
  
  // Actions
  toggleSidebar: () => void;
  setTheme: (theme: 'light' | 'dark') => void;
  updateExecutionProgress: (id: string, progress: ExecutionProgress) => void;
}

export const useAppStore = create<AppState>((set) => ({
  // Initial state and actions
}));
```

## Data Models

### Core Types

```typescript
// types/job.ts
export interface Job {
  job_id: string;
  job_name: string;
  description: string;
  job_type: 'deep_crawl' | 'single_page' | 'pdf_extraction';
  status: 'pending' | 'running' | 'completed' | 'failed' | 'scheduled';
  priority: 'low' | 'normal' | 'high' | 'urgent';
  created_at: string;
  updated_at: string;
  urls: string[];
  schedule?: ScheduleConfig;
  crawl_config: CrawlConfig;
  filter_chain?: FilterChainConfig;
  notifications?: NotificationConfig;
  metadata: JobMetadata;
}

export interface JobExecution {
  execution_id: string;
  job_id: string;
  started_at: string;
  completed_at?: string;
  status: 'running' | 'completed' | 'failed' | 'cancelled';
  progress: ExecutionProgress;
  results?: ExecutionResults;
  error_message?: string;
}

export interface ExecutionProgress {
  urls_discovered: number;
  urls_processed: number;
  urls_remaining: number;
  files_downloaded: number;
  errors: number;
  current_url?: string;
  percentage: number;
}
```

### Form Schemas

```typescript
// types/forms.ts
export const jobConfigSchema = z.object({
  job_name: z.string().min(1, 'Job name is required'),
  description: z.string().optional(),
  job_type: z.enum(['deep_crawl', 'single_page', 'pdf_extraction']),
  priority: z.enum(['low', 'normal', 'high', 'urgent']),
  urls: z.array(z.string().url()).min(1, 'At least one URL is required'),
  schedule: z.object({
    enabled: z.boolean(),
    frequency: z.enum(['hourly', 'daily', 'weekly', 'monthly']).optional(),
    start_time: z.string().optional(),
    timezone: z.string().optional(),
  }).optional(),
  crawl_config: z.object({
    max_depth: z.number().min(1).max(10),
    max_urls: z.number().min(1).max(100000),
    strategy: z.enum(['breadth_first', 'depth_first', 'best_first']),
    request_timeout: z.number().min(5).max(300),
  }),
});

export type JobConfigForm = z.infer<typeof jobConfigSchema>;
```

## Error Handling

### Error Boundary Implementation

```typescript
// components/ErrorBoundary.tsx
export class ErrorBoundary extends Component<Props, State> {
  constructor(props: Props) {
    super(props);
    this.state = { hasError: false, error: null };
  }
  
  static getDerivedStateFromError(error: Error): State {
    return { hasError: true, error };
  }
  
  componentDidCatch(error: Error, errorInfo: ErrorInfo) {
    console.error('Error caught by boundary:', error, errorInfo);
    // Send to error reporting service
  }
  
  render() {
    if (this.state.hasError) {
      return <ErrorFallback error={this.state.error} />;
    }
    
    return this.props.children;
  }
}
```

### API Error Handling

```typescript
// services/error-handler.ts
export class ApiError extends Error {
  constructor(
    public status: number,
    public message: string,
    public details?: any
  ) {
    super(message);
  }
}

export const handleApiError = (error: AxiosError): ApiError => {
  if (error.response) {
    return new ApiError(
      error.response.status,
      error.response.data?.message || 'An error occurred',
      error.response.data
    );
  }
  
  if (error.request) {
    return new ApiError(0, 'Network error - please check your connection');
  }
  
  return new ApiError(0, error.message);
};
```

## Testing Strategy

### Unit Testing

- **Components**: Test rendering, user interactions, and prop handling
- **Hooks**: Test custom hooks with React Testing Library
- **Services**: Mock API calls and test error handling
- **Utils**: Test utility functions with edge cases

### Integration Testing

- **Page flows**: Test complete user journeys
- **API integration**: Test with mock server responses
- **State management**: Test state updates and persistence

### E2E Testing

- **Critical paths**: Job creation, execution, and monitoring
- **Cross-browser compatibility**: Chrome, Firefox, Safari
- **Responsive design**: Desktop, tablet, and mobile viewports

### Testing Tools Configuration

```typescript
// vitest.config.ts
export default defineConfig({
  test: {
    globals: true,
    environment: 'jsdom',
    setupFiles: ['./src/test/setup.ts'],
  },
});

// src/test/setup.ts
import '@testing-library/jest-dom';
import { server } from './mocks/server';

beforeAll(() => server.listen());
afterEach(() => server.resetHandlers());
afterAll(() => server.close());
```

## Performance Optimization

### Code Splitting

```typescript
// Lazy loading for pages
const Dashboard = lazy(() => import('./pages/Dashboard'));
const CreateJob = lazy(() => import('./pages/CreateJob'));
const JobDetails = lazy(() => import('./pages/JobDetails'));

// Route-based code splitting
const AppRoutes = () => (
  <Suspense fallback={<LoadingSpinner />}>
    <Routes>
      <Route path="/" element={<Dashboard />} />
      <Route path="/jobs/create" element={<CreateJob />} />
      <Route path="/jobs/:id" element={<JobDetails />} />
    </Routes>
  </Suspense>
);
```

### Memoization Strategy

```typescript
// Memoize expensive calculations
const JobStatistics = memo(({ jobs }: { jobs: Job[] }) => {
  const stats = useMemo(() => calculateJobStats(jobs), [jobs]);
  
  return <StatisticsDisplay stats={stats} />;
});

// Optimize re-renders with React.memo
export const JobCard = memo(({ job, onAction }: JobCardProps) => {
  const handleAction = useCallback(
    (action: string) => onAction(job.job_id, action),
    [job.job_id, onAction]
  );
  
  return (
    <Card>
      {/* Job card content */}
    </Card>
  );
});
```

### Bundle Optimization

```typescript
// vite.config.ts
export default defineConfig({
  build: {
    rollupOptions: {
      output: {
        manualChunks: {
          vendor: ['react', 'react-dom'],
          ui: ['@radix-ui/react-dialog', '@radix-ui/react-dropdown-menu'],
          charts: ['recharts'],
        },
      },
    },
  },
});
```

## Security Considerations

### Authentication Integration

```typescript
// services/auth.ts
export class AuthService {
  private token: string | null = null;
  
  async login(credentials: LoginCredentials): Promise<AuthResult>
  async logout(): Promise<void>
  async refreshToken(): Promise<string>
  
  getToken(): string | null
  isAuthenticated(): boolean
}

// API interceptor for authentication
apiClient.interceptors.request.use((config) => {
  const token = authService.getToken();
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});
```

### Input Validation

```typescript
// All user inputs validated with Zod schemas
const urlSchema = z.string().url('Invalid URL format');
const jobNameSchema = z.string().min(1).max(100);

// Sanitize user inputs
const sanitizeInput = (input: string): string => {
  return DOMPurify.sanitize(input);
};
```

### Content Security Policy

```html
<!-- public/index.html -->
<meta http-equiv="Content-Security-Policy" 
      content="default-src 'self'; 
               script-src 'self' 'unsafe-inline'; 
               style-src 'self' 'unsafe-inline'; 
               connect-src 'self' ws://localhost:*;">
```

## Deployment Strategy

### Build Configuration

```typescript
// vite.config.ts
export default defineConfig({
  define: {
    __APP_VERSION__: JSON.stringify(process.env.npm_package_version),
  },
  build: {
    outDir: 'dist',
    sourcemap: true,
    minify: 'terser',
  },
});
```

### Environment Configuration

```bash
# .env.production
VITE_API_BASE_URL=https://api.example.com
VITE_WS_URL=wss://api.example.com/ws
VITE_SENTRY_DSN=https://...
```

### Docker Configuration

```dockerfile
# Dockerfile
FROM node:18-alpine as builder
WORKDIR /app
COPY package*.json ./
RUN npm ci
COPY . .
RUN npm run build

FROM nginx:alpine
COPY --from=builder /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/nginx.conf
EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

## Migration Strategy

### Phase 1: Foundation Setup
- Set up React project with TypeScript and Vite
- Configure Tailwind CSS and shadcn/ui
- Implement basic routing and layout structure
- Set up API service layer

### Phase 2: Core Pages Migration
- Migrate Dashboard page with job listing
- Implement Create Job page with form validation
- Build Job Details page with real-time updates
- Add basic state management

### Phase 3: Advanced Features
- Implement Analytics page with charts
- Add Settings page with configuration forms
- Integrate WebSocket for real-time updates
- Add AI configuration generator

### Phase 4: Polish and Optimization
- Implement comprehensive error handling
- Add loading states and skeleton screens
- Optimize performance and bundle size
- Add comprehensive testing coverage

### Phase 5: Deployment and Monitoring
- Set up CI/CD pipeline
- Configure monitoring and error tracking
- Perform user acceptance testing
- Deploy to production environment