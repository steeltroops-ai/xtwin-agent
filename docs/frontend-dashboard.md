# Frontend Dashboard & User Interface

## Overview

The XTwin Agent frontend provides a modern, intuitive web interface for users to configure, monitor, and control their AI agents. Built with React and TypeScript, it offers real-time updates, responsive design, and seamless user experience.

## Technology Stack

### Core Framework

**React 18.3+** (Latest stable as of March 2026)
```bash
bun create vite@latest xtwin-dashboard -- --template react-ts
```

**Why React**:
- Component reusability
- Large ecosystem
- Excellent TypeScript support
- Strong community
- Battle-tested at= create<UserStore>((set, get) => ({
  user: null,
  config: null,
  setUser: (user) => set({ user }),
  setConfig: (config) => set({ config }),
  updateConfig: async (updates) => {
    const response = await api.updateConfig(updates)
    set({ config: response.data })
  }
}))
```

### UI Component Library

**shadcn/ui** (Built on Radix UI + Tailwind)
```bash
npx shadcn-ui@latest init
```

**Why shadcn/ui**:
- Copy-paste components (no dependency bloat)
- Fully customizable
- Accessible by default
- Beautiful design
- TypeScript native

**Alternative**: Chakra UI, MUI (if you prefer npm packages)

### Styling

**Tailwind CSS 3.4+**
```bash
npm install -D tailwindcss postcss autoprefixer
npx tailwindcss init -p
```

**Configuration**:
```javascript
// tailwind.config.js
module.exports = {
  content: ['./src/**/*.{js,jsx,ts,tsx}'],
  theme: {
    extend: {
      colors: {
        primary: '#0066FF',
        secondary: '#6B7280',
        success: '#10B981',
        warning: '#F59E0B',
        error: '#EF4444'
      }
    }
  },
  plugins: [require('@tailwindcss/forms')]
}
```

### Data Fetching

**TanStack Query (React Query) 5.0+**
```bash
npm install @tanstack/react-query
```

**Why React Query**:
- Automatic caching
- Background refetching
- Optimistic updates
- Pagination support
- Real-time updates

**Example Usage**:
```typescript
import { useQuery, useMutation } from '@tanstack/react-query'

function Dashboard() {
  // Fetch user data
  const { data: user, isLoading } = useQuery({
    queryKey: ['user'],
    queryFn: () => api.getUser()
  })
  
  // Update config mutation
  const updateConfig = useMutation({
    mutationFn: (config: UserConfig) => api.updateConfig(config),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['user'] })
    }
  })
  
  return <div>...</div>
}
```

### Real-Time Updates

**Socket.IO Client 4.7+**
```bash
npm install socket.io-client
```

**WebSocket Connection**:
```typescript
import { io } from 'socket.io-client'

const socket = io('wss://api.xtwin.app', {
  auth: {
    token: localStorage.getItem('auth_token')
  }
})

// Listen for new tweets
socket.on('tweet_posted', (tweet) => {
  queryClient.setQueryData(['tweets'], (old) => [tweet, ...old])
})

// Listen for engagement updates
socket.on('engagement_update', (data) => {
  queryClient.invalidateQueries({ queryKey: ['analytics'] })
})
```

### Charts & Visualization

**Recharts 2.12+**
```bash
npm install recharts
```

**Example Chart**:
```typescript
import { LineChart, Line, XAxis, YAxis, Tooltip } from 'recharts'

function EngagementChart({ data }) {
  return (
    <LineChart width={600} height={300} data={data}>
      <XAxis dataKey="date" />
      <YAxis />
      <Tooltip />
      <Line type="monotone" dataKey="engagement" stroke="#0066FF" />
    </LineChart>
  )
}
```

### Form Handling

**React Hook Form 7.51+**
```bash
npm install react-hook-form zod @hookform/resolvers
```

**Example Form**:
```typescript
import { useForm } from 'react-hook-form'
import { zodResolver } from '@hookform/resolvers/zod'
import { z } from 'zod'

const configSchema = z.object({
  maxTweetsPerDay: z.number().min(1).max(50),
  preferredTones: z.array(z.string()).min(1),
  topicsWhitelist: z.array(z.string())
})

function ConfigForm() {
  const { register, handleSubmit, formState: { errors } } = useForm({
    resolver: zodResolver(configSchema)
  })
  
  const onSubmit = (data) => {
    updateConfig.mutate(data)
  }
  
  return (
    <form onSubmit={handleSubmit(onSubmit)}>
      <input {...register('maxTweetsPerDay')} type="number" />
      {errors.maxTweetsPerDay && <span>{errors.maxTweetsPerDay.message}</span>}
      <button type="submit">Save</button>
    </form>
  )
}
```

### Routing

**React Router 6.22+**
```bash
npm install react-router-dom
```

**Route Configuration**:
```typescript
import { BrowserRouter, Routes, Route } from 'react-router-dom'

function App() {
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/" element={<Landing />} />
        <Route path="/login" element={<Login />} />
        <Route path="/signup" element={<Signup />} />
        <Route path="/dashboard" element={<Dashboard />}>
          <Route index element={<Overview />} />
          <Route path="config" element={<Configuration />} />
          <Route path="style" element={<StyleTraining />} />
          <Route path="queue" element={<ContentQueue />} />
          <Route path="analytics" element={<Analytics />} />
        </Route>
      </Routes>
    </BrowserRouter>
  )
}
```

## Application Structure

### Project Layout

```
xtwin-dashboard/
├── public/
│   ├── favicon.ico
│   └── index.html
├── src/
│   ├── components/
│   │   ├── ui/              # shadcn/ui components
│   │   ├── layout/
│   │   │   ├── Header.tsx
│   │   │   ├── Sidebar.tsx
│   │   │   └── Layout.tsx
│   │   ├── dashboard/
│   │   │   ├── Overview.tsx
│   │   │   ├── TweetCard.tsx
│   │   │   └── EngagementChart.tsx
│   │   ├── config/
│   │   │   ├── BasicSettings.tsx
│   │   │   ├── StyleSettings.tsx
│   │   │   └── AdvancedSettings.tsx
│   │   └── auth/
│   │       ├── LoginForm.tsx
│   │       └── SignupForm.tsx
│   ├── pages/
│   │   ├── Landing.tsx
│   │   ├── Dashboard.tsx
│   │   ├── Configuration.tsx
│   │   ├── StyleTraining.tsx
│   │   ├── ContentQueue.tsx
│   │   └── Analytics.tsx
│   ├── hooks/
│   │   ├── useAuth.ts
│   │   ├── useConfig.ts
│   │   ├── useTweets.ts
│   │   └── useWebSocket.ts
│   ├── lib/
│   │   ├── api.ts
│   │   ├── socket.ts
│   │   └── utils.ts
│   ├── stores/
│   │   ├── userStore.ts
│   │   ├── configStore.ts
│   │   └── tweetStore.ts
│   ├── types/
│   │   ├── user.ts
│   │   ├── tweet.ts
│   │   └── config.ts
│   ├── App.tsx
│   ├── main.tsx
│   └── index.css
├── package.json
├── tsconfig.json
├── vite.config.ts
└── tailwind.config.js
```

## Key Pages & Components

### 1. Landing Page

**Features**:
- Hero section with value proposition
- Feature highlights
- Pricing tiers
- Testimonials
- CTA buttons

**Tech**:
- Framer Motion for animations
- Responsive design
- SEO optimized

### 2. Authentication

**Login/Signup**:
```typescript
function LoginForm() {
  const navigate = useNavigate()
  const { login } = useAuth()
  
  const { register, handleSubmit } = useForm()
  
  const onSubmit = async (data) => {
    try {
      await login(data.email, data.password)
      navigate('/dashboard')
    } catch (error) {
      toast.error('Login failed')
    }
  }
  
  return (
    <form onSubmit={handleSubmit(onSubmit)}>
      <input {...register('email')} type="email" placeholder="Email" />
      <input {...register('password')} type="password" placeholder="Password" />
      <button type="submit">Login</button>
    </form>
  )
}
```

**Twitter OAuth**:
```typescript
function ConnectTwitter() {
  const handleConnect = () => {
    // Redirect to backend OAuth endpoint
    window.location.href = `${API_BASE}/auth/twitter/connect`
  }
  
  return (
    <button onClick={handleConnect}>
      <TwitterIcon /> Connect Twitter Account
    </button>
  )
}
```

### 3. Dashboard Overview

**Components**:
- Stats cards (tweets posted, engagement rate, followers)
- Recent tweets list
- Engagement chart
- Quick actions

```typescript
function Overview() {
  const { data: stats } = useQuery({
    queryKey: ['stats'],
    queryFn: () => api.getStats()
  })
  
  const { data: recentTweets } = useQuery({
    queryKey: ['tweets', 'recent'],
    queryFn: () => api.getRecentTweets(10)
  })
  
  return (
    <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
      <StatCard title="Tweets Today" value={stats?.tweetsToday} />
      <StatCard title="Engagement Rate" value={`${stats?.engagementRate}%`} />
      <StatCard title="Followers" value={stats?.followers} />
      
      <div className="col-span-3">
        <EngagementChart data={stats?.engagementHistory} />
      </div>
      
      <div className="col-span-3">
        <RecentTweets tweets={recentTweets} />
      </div>
    </div>
  )
}
```

### 4. Configuration Page

**Tabbed Interface**:
```typescript
function Configuration() {
  const [activeTab, setActiveTab] = useState('basic')
  
  return (
    <div>
      <Tabs value={activeTab} onValueChange={setActiveTab}>
        <TabsList>
          <TabsTrigger value="basic">Basic</TabsTrigger>
          <TabsTrigger value="style">Style & Tone</TabsTrigger>
          <TabsTrigger value="content">Content</TabsTrigger>
          <TabsTrigger value="interaction">Interaction</TabsTrigger>
          <TabsTrigger value="advanced">Advanced</TabsTrigger>
        </TabsList>
        
        <TabsContent value="basic">
          <BasicSettings />
        </TabsContent>
        
        <TabsContent value="style">
          <StyleSettings />
        </TabsContent>
        
        {/* ... other tabs */}
      </Tabs>
    </div>
  )
}
```

**Settings Form**:
```typescript
function BasicSettings() {
  const { data: config } = useQuery({
    queryKey: ['config'],
    queryFn: () => api.getConfig()
  })
  
  const updateConfig = useMutation({
    mutationFn: (data) => api.updateConfig(data),
    onSuccess: () => {
      toast.success('Settings saved')
      queryClient.invalidateQueries({ queryKey: ['config'] })
    }
  })
  
  const { register, handleSubmit } = useForm({
    defaultValues: config
  })
  
  return (
    <form onSubmit={handleSubmit(updateConfig.mutate)}>
      <div className="space-y-4">
        <div>
          <label>Max Tweets Per Day</label>
          <input {...register('maxTweetsPerDay')} type="number" />
        </div>
        
        <div>
          <label>Min Hours Between Tweets</label>
          <input {...register('minHoursBetweenTweets')} type="number" step="0.5" />
        </div>
        
        <div>
          <label>Reply to Mutuals Only</label>
          <input {...register('replyToMutualsOnly')} type="checkbox" />
        </div>
        
        <button type="submit">Save Settings</button>
      </div>
    </form>
  )
}
```

### 5. Style Training Page

**Upload Interface**:
```typescript
function StyleTraining() {
  const [file, setFile] = useState<File | null>(null)
  const [uploading, setUploading] = useState(false)
  
  const uploadArchive = useMutation({
    mutationFn: (file: File) => {
      const formData = new FormData()
      formData.append('archive', file)
      return api.uploadTwitterArchive(formData)
    },
    onSuccess: () => {
      toast.success('Archive uploaded successfully')
      queryClient.invalidateQueries({ queryKey: ['styleProfile'] })
    }
  })
  
  const handleUpload = () => {
    if (file) {
      uploadArchive.mutate(file)
    }
  }
  
  return (
    <div>
      <h2>Train Your Style</h2>
      
      <div className="border-2 border-dashed rounded-lg p-8">
        <input
          type="file"
          accept=".zip"
          onChange={(e) => setFile(e.target.files?.[0] || null)}
        />
        <button onClick={handleUpload} disabled={!file || uploading}>
          Upload Twitter Archive
        </button>
      </div>
      
      <StyleProfilePreview />
    </div>
  )
}
```

**Style Profile Display**:
```typescript
function StyleProfilePreview() {
  const { data: profile } = useQuery({
    queryKey: ['styleProfile'],
    queryFn: () => api.getStyleProfile()
  })
  
  if (!profile) return <div>No style profile yet</div>
  
  return (
    <div className="grid grid-cols-2 gap-4">
      <div>
        <h3>Tone Distribution</h3>
        <PieChart data={profile.toneDistribution} />
      </div>
      
      <div>
        <h3>Topic Preferences</h3>
        <BarChart data={profile.topicPreferences} />
      </div>
      
      <div>
        <h3>Common Phrases</h3>
        <ul>
          {profile.commonPhrases.map(phrase => (
            <li key={phrase}>{phrase}</li>
          ))}
        </ul>
      </div>
      
      <div>
        <h3>Writing Stats</h3>
        <dl>
          <dt>Avg Length</dt>
          <dd>{profile.avgLength} characters</dd>
          <dt>Emoji Usage</dt>
          <dd>{profile.emojiFrequency}</dd>
        </dl>
      </div>
    </div>
  )
}
```

### 6. Content Queue

**Tweet Queue Management**:
```typescript
function ContentQueue() {
  const { data: queue } = useQuery({
    queryKey: ['queue'],
    queryFn: () => api.getContentQueue()
  })
  
  const approveTweet = useMutation({
    mutationFn: (tweetId: string) => api.approveTweet(tweetId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['queue'] })
    }
  })
  
  const rejectTweet = useMutation({
    mutationFn: (tweetId: string) => api.rejectTweet(tweetId),
    onSuccess: () => {
      queryClient.invalidateQueries({ queryKey: ['queue'] })
    }
  })
  
  return (
    <div>
      <h2>Content Queue</h2>
      
      <div className="space-y-4">
        {queue?.map(tweet => (
          <TweetCard
            key={tweet.id}
            tweet={tweet}
            onApprove={() => approveTweet.mutate(tweet.id)}
            onReject={() => rejectTweet.mutate(tweet.id)}
          />
        ))}
      </div>
    </div>
  )
}
```

**Tweet Card Component**:
```typescript
function TweetCard({ tweet, onApprove, onReject }) {
  return (
    <div className="border rounded-lg p-4">
      <div className="flex items-start justify-between">
        <div className="flex-1">
          <p className="text-lg">{tweet.content}</p>
          
          {tweet.mediaUrls?.length > 0 && (
            <div className="mt-2">
              <img src={tweet.mediaUrls[0]} alt="" className="rounded" />
            </div>
          )}
          
          <div className="mt-2 flex gap-2">
            <Badge>{tweet.tone}</Badge>
            {tweet.topics?.map(topic => (
              <Badge key={topic} variant="outline">{topic}</Badge>
            ))}
          </div>
          
          <div className="mt-2 text-sm text-gray-500">
            Scheduled for: {new Date(tweet.scheduledFor).toLocaleString()}
          </div>
        </div>
        
        <div className="flex gap-2">
          <button onClick={onApprove} className="btn-primary">
            Approve
          </button>
          <button onClick={onReject} className="btn-secondary">
            Reject
          </button>
        </div>
      </div>
    </div>
  )
}
```

### 7. Analytics Dashboard

**Comprehensive Analytics**:
```typescript
function Analytics() {
  const [timeRange, setTimeRange] = useState('7d')
  
  const { data: analytics } = useQuery({
    queryKey: ['analytics', timeRange],
    queryFn: () => api.getAnalytics(timeRange)
  })
  
  return (
    <div>
      <div className="flex justify-between items-center mb-6">
        <h2>Analytics</h2>
        <select value={timeRange} onChange={(e) => setTimeRange(e.target.value)}>
          <option value="7d">Last 7 days</option>
          <option value="30d">Last 30 days</option>
          <option value="90d">Last 90 days</option>
        </select>
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
        <MetricCard title="Total Tweets" value={analytics?.totalTweets} />
        <MetricCard title="Avg Engagement" value={`${analytics?.avgEngagement}%`} />
        <MetricCard title="Total Likes" value={analytics?.totalLikes} />
        <MetricCard title="Follower Growth" value={`+${analytics?.followerGrowth}`} />
      </div>
      
      <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <Card>
          <CardHeader>Engagement Over Time</CardHeader>
          <CardContent>
            <EngagementChart data={analytics?.engagementHistory} />
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader>Top Performing Tweets</CardHeader>
          <CardContent>
            <TopTweetsList tweets={analytics?.topTweets} />
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader>Tone Performance</CardHeader>
          <CardContent>
            <TonePerformanceChart data={analytics?.tonePerformance} />
          </CardContent>
        </Card>
        
        <Card>
          <CardHeader>Posting Times</CardHeader>
          <CardContent>
            <HeatMap data={analytics?.postingTimes} />
          </CardContent>
        </Card>
      </div>
    </div>
  )
}
```

## API Integration

### API Client

```typescript
// lib/api.ts
import axios from 'axios'

const API_BASE = import.meta.env.VITE_API_BASE_URL

const api = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Add auth token to requests
api.interceptors.request.use((config) => {
  const token = localStorage.getItem('auth_token')
  if (token) {
    config.headers.Authorization = `Bearer ${token}`
  }
  return config
})

// Handle errors
api.interceptors.response.use(
  (response) => response,
  (error) => {
    if (error.response?.status === 401) {
      // Redirect to login
      window.location.href = '/login'
    }
    return Promise.reject(error)
  }
)

export const apiClient = {
  // Auth
  login: (email: string, password: string) =>
    api.post('/auth/login', { email, password }),
  
  signup: (data: SignupData) =>
    api.post('/auth/signup', data),
  
  // User
  getUser: () =>
    api.get('/users/me'),
  
  getConfig: () =>
    api.get('/users/me/config'),
  
  updateConfig: (config: Partial<UserConfig>) =>
    api.put('/users/me/config', config),
  
  // Tweets
  getTweets: (params?: { limit?: number; offset?: number }) =>
    api.get('/tweets', { params }),
  
  getContentQueue: () =>
    api.get('/content/queue'),
  
  approveTweet: (tweetId: string) =>
    api.post(`/content/queue/${tweetId}/approve`),
  
  rejectTweet: (tweetId: string) =>
    api.post(`/content/queue/${tweetId}/reject`),
  
  // Style
  uploadTwitterArchive: (formData: FormData) =>
    api.post('/style/upload-archive', formData, {
      headers: { 'Content-Type': 'multipart/form-data' }
    }),
  
  getStyleProfile: () =>
    api.get('/style/profile'),
  
  // Analytics
  getAnalytics: (timeRange: string) =>
    api.get('/analytics', { params: { timeRange } }),
  
  getStats: () =>
    api.get('/analytics/stats')
}
```

## Deployment

### Build Configuration

```typescript
// vite.config.ts
import { defineConfig } from 'vite'
import react from '@vitejs/plugin-react'
import path from 'path'

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      '@': path.resolve(__dirname, './src')
    }
  },
  build: {
    outDir: 'dist',
    sourcemap: true,
    rollupOptions: {
      output: {
        manualChunks: {
          'react-vendor': ['react', 'react-dom', 'react-router-dom'],
          'ui-vendor': ['@radix-ui/react-dialog', '@radix-ui/react-tabs'],
          'chart-vendor': ['recharts']
        }
      }
    }
  }
})
```

### Hosting Options

**Vercel** (Recommended):
```bash
npm install -g vercel
vercel --prod
```

**Netlify**:
```bash
npm run build
netlify deploy --prod --dir=dist
```

**AWS S3 + CloudFront**:
```bash
npm run build
aws s3 sync dist/ s3://xtwin-dashboard
aws cloudfront create-invalidation --distribution-id XXX --paths "/*"
```

### Environment Variables

```bash
# .env.production
VITE_API_BASE_URL=https://api.xtwin.app
VITE_WS_URL=wss://api.xtwin.app
VITE_SENTRY_DSN=https://...
```

## Performance Optimization

### Code Splitting

```typescript
import { lazy, Suspense } from 'react'

const Analytics = lazy(() => import('./pages/Analytics'))

function App() {
  return (
    <Suspense fallback={<Loading />}>
      <Analytics />
    </Suspense>
  )
}
```

### Image Optimization

```typescript
import { useState } from 'react'

function OptimizedImage({ src, alt }) {
  const [loaded, setLoaded] = useState(false)
  
  return (
    <div className="relative">
      {!loaded && <Skeleton />}
      <img
        src={src}
        alt={alt}
        loading="lazy"
        onLoad={() => setLoaded(true)}
        className={loaded ? 'opacity-100' : 'opacity-0'}
      />
    </div>
  )
}
```

### Bundle Size Analysis

```bash
npm run build
npx vite-bundle-visualizer
```

## Testing

### Unit Tests (Vitest)

```bash
npm install -D vitest @testing-library/react @testing-library/jest-dom
```

```typescript
import { render, screen } from '@testing-library/react'
import { describe, it, expect } from 'vitest'
import { TweetCard } from './TweetCard'

describe('TweetCard', () => {
  it('renders tweet content', () => {
    const tweet = {
      id: '1',
      content: 'Test tweet',
      tone: 'reflective'
    }
    
    render(<TweetCard tweet={tweet} />)
    expect(screen.getByText('Test tweet')).toBeInTheDocument()
  })
})
```

### E2E Tests (Playwright)

```bash
npm install -D @playwright/test
```

```typescript
import { test, expect } from '@playwright/test'

test('user can login', async ({ page }) => {
  await page.goto('http://localhost:3000/login')
  await page.fill('input[name="email"]', 'test@example.com')
  await page.fill('input[name="password"]', 'password')
  await page.click('button[type="submit"]')
  await expect(page).toHaveURL('/dashboard')
})
```

---

This frontend architecture provides a modern, performant, and maintainable user interface for XTwin Agent, leveraging the latest stable technologies as of March 2026.
