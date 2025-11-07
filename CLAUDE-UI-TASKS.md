# UI Implementation Tasks - DevOps-IT Orchestrator

Build a modern, production-ready web interface for the DevOps-IT Orchestrator with React 18, TypeScript, and Tailwind CSS.

## Tech Stack
- **Frontend**: React 18 + TypeScript + Vite
- **Styling**: Tailwind CSS v4 + shadcn/ui components
- **Routing**: React Router v6
- **State**: Zustand
- **API**: Axios with interceptors
- **Workflow Editor**: React Flow (drag-and-drop)
- **Charts**: Recharts
- **Icons**: Lucide React
- **Code Editor**: Monaco Editor
- **Real-time**: WebSocket client

## Core Features to Implement

### 1. Layout & Navigation
- Responsive sidebar with collapsible menu
- Top header with breadcrumbs and user menu
- Dark/light theme toggle
- Mobile-responsive hamburger menu
- Global search (Cmd+K)
- Notification bell with dropdown

### 2. AI Chat Interface (Cursor-style)
**Right-side collapsible panel (400px default, resizable)**
- Message bubbles (user vs AI styling)
- Auto-scroll to latest message
- Multi-line text input with auto-expand
- Send button with loading state
- Typing indicator animation
- Timestamp display
- Message actions (copy, regenerate, feedback)
- Conversation history sidebar
- Slash commands (/deploy, /rollback, /status)
- @ mentions for tasks/workflows
- Streaming response animation
- Context preservation across sessions

### 3. Dashboard Page
- System overview cards (total tasks, active, completed, failed)
- Recent task activity list with status indicators
- Component health status grid
- Real-time metrics (success rate, avg duration)
- Responsive grid layout
- Quick action buttons

### 4. Tasks Page
- Filterable/sortable task table
- Status filters (All, Running, Completed, Failed, Queued)
- Search by name/description
- Date range filter
- Agent type filter
- Bulk actions (Cancel, Retry, Delete)
- Task priority indicators
- Infinite scroll or pagination
- Task detail modal with:
  - Metadata (ID, created, duration, user)
  - Execution plan visualization
  - Subtask list with status
  - Execution logs viewer with filtering
  - Result display with syntax highlighting
  - Related tasks section
  - Actions (Cancel, Retry, Clone, Share)

### 5. Workflows Page
- Workflow card grid view
- Workflow metadata (name, description, nodes, last run, status)
- Status badges (active, draft)
- Action buttons (Run, Edit, Delete)
- Workflow templates library
- **Visual Workflow Editor** (React Flow):
  - Drag-and-drop canvas with zoom/pan
  - Custom node types (Task, Agent, Condition, Parallel, Approval, Start/End)
  - Custom edge types (Success, Failure, Conditional)
  - Node palette for drag-and-drop
  - Minimap for large workflows
  - Grid and snap-to-grid
  - Undo/redo functionality
  - Node configuration panel (slide-out)
  - Real-time execution visualization
  - Animated progress indicators
  - Execution path highlighting
  - Node context menu (Edit, Delete, Duplicate, View Logs)
  - Node status colors (Pending, Running, Success, Failed, Queued)

### 6. Health Monitor Page
- System health overview cards
- Total components, healthy, degraded, unhealthy counts
- Average response time
- Agent health cards with status indicators
- Infrastructure health (PostgreSQL, Qdrant, RabbitMQ, MinIO)
- Response time charts
- Error rate graphs
- Recent alerts section with severity
- Alert acknowledgment workflow
- Component detail drill-down

### 7. Snapshots & Rollback
- Visual timeline of snapshots
- Snapshot cards with metadata
- Before/after comparison view
- Snapshot search and filtering
- Snapshot tagging
- Rollback wizard with snapshot selection
- Rollback impact preview
- Rollback confirmation dialog
- Rollback progress tracker
- Rollback history view
- Snapshot download option

### 8. History & Audit
- Chronological task history timeline
- History filtering (user, date, status, agent)
- History search functionality
- Task comparison view (compare two executions)
- History export (CSV, JSON)
- History statistics (success rate, avg duration)
- Calendar heatmap visualization
- Audit log table with advanced filtering
- Audit event type filter
- User activity tracking view
- Resource access audit trail
- Audit log export for compliance

### 9. Pattern Library
- Pattern card grid view
- Pattern search and filtering
- Pattern categories/tags
- Pattern usage statistics display
- Pattern success rate visualization
- Pattern recommendation engine UI
- Pattern detail view
- Pattern creation wizard
- Pattern parameter editor
- Pattern testing interface
- Pattern versioning UI
- Pattern comparison view
- Pattern export/import

### 10. Advanced Features
- **Command Palette** (Cmd+K):
  - Fuzzy search for all actions
  - Recent actions history
  - Keyboard shortcut hints
  - Action categories
- **Real-time Collaboration**:
  - Presence indicators (who's viewing)
  - Real-time cursor tracking
  - Comment system on tasks/workflows
  - @mentions for team members
  - Activity feed
- **Notification System**:
  - Toast notifications for events
  - Notification center with history
  - Notification preferences
  - Email/Slack integration settings
  - Notification grouping
- **Settings Page**:
  - User profile editor
  - Theme customization
  - Notification preferences
  - API key management UI
  - Integration configuration
  - Team management (admin)
  - Role and permission editor (admin)

### 11. Mobile & PWA
- Responsive layouts for all views
- Mobile-optimized navigation
- Touch gestures for workflow editor
- Mobile task list view
- Mobile chat interface
- Service worker for offline support
- App manifest
- Push notifications

## API Integration

### Endpoints to Connect
```typescript
// Health
GET /api/v1/health - System health
GET /api/v1/health/dashboard - Dashboard data
GET /api/v1/health/components/{id} - Component health

// Tasks
GET /api/v1/tasks - List tasks
GET /api/v1/tasks/{id} - Get task
POST /api/v1/tasks - Create task
POST /api/v1/tasks/{id}/cancel - Cancel task
WS /api/v1/tasks/{id}/stream - Real-time updates

// Workflows
GET /api/v1/workflows - List workflows
POST /api/v1/workflows - Create workflow
PUT /api/v1/workflows/{id} - Update workflow
POST /api/v1/workflows/{id}/execute - Run workflow

// Snapshots
GET /api/v1/snapshots - List snapshots
POST /api/v1/snapshots/{id}/rollback - Execute rollback

// Patterns
GET /api/v1/patterns - List patterns
POST /api/v1/patterns/search - Find similar patterns

// Chat
POST /api/v1/chat - Send message
GET /api/v1/chat/history - Get history
```

## Design Principles

### Visual Design
- **Inspired by**: Cursor, Linear, Vercel, GitHub Actions
- **Color Palette**: Professional blues and grays with status colors
- **Typography**: Clean, readable fonts (system fonts)
- **Spacing**: Consistent 4px/8px grid system
- **Shadows**: Subtle elevation for cards and modals
- **Animations**: Smooth transitions (200-300ms)

### UX Principles
- **Fast**: Instant feedback, optimistic updates
- **Intuitive**: Clear labels, familiar patterns
- **Accessible**: WCAG 2.1 AA compliant, keyboard navigation
- **Responsive**: Mobile-first approach
- **Forgiving**: Undo/redo, confirmation dialogs for destructive actions

## Component Structure

```
frontend/
├── src/
│   ├── components/
│   │   ├── ui/              # shadcn/ui primitives
│   │   │   ├── button.tsx
│   │   │   ├── card.tsx
│   │   │   ├── dialog.tsx
│   │   │   ├── dropdown.tsx
│   │   │   ├── input.tsx
│   │   │   ├── select.tsx
│   │   │   └── toast.tsx
│   │   ├── Layout.tsx       # Main layout with sidebar
│   │   ├── ChatPanel.tsx    # AI chat interface
│   │   ├── Sidebar.tsx      # Navigation sidebar
│   │   ├── Header.tsx       # Top header
│   │   └── CommandPalette.tsx
│   ├── pages/
│   │   ├── Dashboard.tsx
│   │   ├── Tasks.tsx
│   │   ├── Workflows.tsx
│   │   ├── WorkflowEditor.tsx
│   │   ├── Health.tsx
│   │   ├── Snapshots.tsx
│   │   ├── History.tsx
│   │   ├── Patterns.tsx
│   │   └── Settings.tsx
│   ├── features/            # Feature-specific components
│   │   ├── tasks/
│   │   ├── workflows/
│   │   ├── health/
│   │   └── chat/
│   ├── lib/
│   │   ├── api.ts           # API client
│   │   ├── websocket.ts     # WebSocket client
│   │   └── utils.ts         # Utilities
│   ├── hooks/               # Custom React hooks
│   ├── store/               # Zustand stores
│   ├── types/               # TypeScript types
│   └── App.tsx
```

## Key Implementation Notes

1. **WebSocket Integration**: Real-time updates for task execution, health monitoring, and collaborative features
2. **Optimistic Updates**: Update UI immediately, rollback on error
3. **Error Boundaries**: Graceful error handling with fallback UI
4. **Code Splitting**: Lazy load routes and heavy components
5. **Caching**: Cache API responses, invalidate on mutations
6. **Accessibility**: ARIA labels, keyboard navigation, focus management
7. **Performance**: Virtual scrolling for large lists, debounced search, memoization
8. **Testing**: Unit tests (Vitest), component tests (React Testing Library), E2E (Playwright)

## Success Criteria

- ✅ All pages load in < 1 second
- ✅ Real-time updates with < 100ms latency
- ✅ Mobile responsive (works on 320px+ screens)
- ✅ Keyboard accessible (all actions via keyboard)
- ✅ Dark mode support
- ✅ Works offline (PWA with service worker)
- ✅ Bundle size < 500KB gzipped
- ✅ Lighthouse score > 90

Build this as a production-ready, enterprise-grade UI with clean code, comprehensive error handling, and excellent user experience.
