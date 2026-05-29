export type TicketStatus = 'open' | 'in_progress' | 'resolved' | 'closed'
export type TicketPriority = 'critical' | 'high' | 'medium' | 'low'
export type TicketCategory =
  | 'billing'
  | 'technical'
  | 'account'
  | 'shipping'
  | 'product'
  | 'refund'
  | 'complaint'
  | 'feature_request'
  | 'other'

export type MessageRole = 'customer' | 'agent' | 'ai' | 'system'
export type UserRole = 'admin' | 'agent' | 'customer'

export interface User {
  id: number
  email: string
  full_name: string
  role: UserRole
  is_active: boolean
  created_at: string
}

export interface Message {
  id: number
  role: MessageRole
  content: string
  is_internal: boolean
  author_name: string | null
  created_at: string
}

export interface Ticket {
  id: number
  title: string
  description: string
  customer_name: string
  customer_email: string
  category: TicketCategory | null
  priority: TicketPriority
  status: TicketStatus
  sentiment: string | null
  ai_response: string | null
  ai_response_approved: boolean
  final_response: string | null
  agent_trace: AgentTrace | null
  assigned_agent_id: number | null
  resolved_at: string | null
  created_at: string
  updated_at: string
  messages: Message[]
}

export interface TicketListItem {
  id: number
  title: string
  customer_name: string
  customer_email: string
  category: TicketCategory | null
  priority: TicketPriority
  status: TicketStatus
  sentiment: string | null
  created_at: string
  updated_at: string
}

export interface AgentStep {
  agent: string
  status: 'success' | 'error'
  output?: Record<string, unknown>
  error?: string
}

export interface AgentTrace {
  steps: AgentStep[]
  triage_reasoning: string | null
  requires_escalation: boolean
  knowledge_docs: number
  confidence: number | null
  suggested_actions: string[]
  processing_ms: number
}

export interface AgentRunResponse {
  ticket_id: number
  status: string
  ai_response: string
  agent_trace: AgentTrace
  processing_time_ms: number
}

export interface Stats {
  total_tickets: number
  open_tickets: number
  in_progress_tickets: number
  resolved_tickets: number
  avg_resolution_time_hours: number
  tickets_by_category: Record<string, number>
  tickets_by_priority: Record<string, number>
  tickets_last_7_days: Array<{ date: string; count: number }>
}

export interface AuthState {
  user: User | null
  token: string | null
  isAuthenticated: boolean
  login: (token: string, user: User) => void
  logout: () => void
}

export interface CreateTicketPayload {
  title: string
  description: string
  customer_name: string
  customer_email: string
}

export interface UpdateTicketPayload {
  status?: TicketStatus
  priority?: TicketPriority
  category?: TicketCategory
  final_response?: string
  ai_response_approved?: boolean
  assigned_agent_id?: number
}
