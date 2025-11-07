export interface Task {
  id: string
  name: string
  description: string
  type: 'DEVOPS' | 'IT' | 'HYBRID'
  status: 'PENDING' | 'PLANNING' | 'EXECUTING' | 'VALIDATING' | 'COMPLETED' | 'FAILED' | 'CANCELLED'
  created_at: string
  updated_at?: string
  completed_at?: string
  user_id?: string
  results?: any
  error_message?: string
  execution_plan?: ExecutionPlan
  subtasks?: SubTask[]
}

export interface ExecutionPlan {
  steps: ExecutionStep[]
  estimated_duration?: number
}

export interface ExecutionStep {
  id: string
  name: string
  description: string
  agent: string
  status: string
  order: number
}

export interface SubTask {
  id: string
  name: string
  status: string
  result?: any
}

export interface Workflow {
  id: string
  name: string
  description: string
  status: 'active' | 'draft' | 'archived'
  nodes: WorkflowNode[]
  edges: WorkflowEdge[]
  created_at: string
  updated_at?: string
  last_run?: string
}

export interface WorkflowNode {
  id: string
  type: 'task' | 'agent' | 'condition' | 'parallel' | 'approval' | 'start' | 'end'
  data: {
    label: string
    description?: string
    config?: any
  }
  position: { x: number; y: number }
}

export interface WorkflowEdge {
  id: string
  source: string
  target: string
  type?: 'success' | 'failure' | 'conditional'
  label?: string
}

export interface HealthStatus {
  status: string
  overall_status: 'healthy' | 'degraded' | 'unhealthy'
  components?: Record<string, ComponentHealth>
  timestamp?: string
}

export interface ComponentHealth {
  status: 'healthy' | 'degraded' | 'unhealthy' | 'unconfigured'
  message?: string
  response_time?: number
  error_rate?: number
  last_check?: string
}

export interface DashboardMetrics {
  total_tasks: number
  active_tasks: number
  completed_tasks: number
  failed_tasks: number
  success_rate: number
  avg_duration: number
  recent_tasks: Task[]
}

export interface ChatMessage {
  id: string
  role: 'user' | 'assistant'
  content: string
  timestamp: string
  status?: 'sending' | 'sent' | 'error'
}

export interface Pattern {
  id: string
  name: string
  description: string
  category: string
  tags: string[]
  usage_count: number
  success_rate: number
  pattern_data: any
  created_at: string
}

export interface Snapshot {
  id: string
  name: string
  description?: string
  timestamp: string
  size?: number
  metadata?: any
  tags?: string[]
}

export interface AuditLog {
  id: string
  timestamp: string
  user_id?: string
  action: string
  resource_type: string
  resource_id: string
  details?: any
  ip_address?: string
}
