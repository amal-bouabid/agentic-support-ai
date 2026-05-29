import { Search, SlidersHorizontal } from 'lucide-react'

interface Filters {
  status: string
  priority: string
  category: string
  search: string
}

interface TicketFiltersProps {
  filters: Filters
  onChange: (filters: Filters) => void
}

const STATUS_OPTIONS = ['', 'open', 'in_progress', 'resolved', 'closed']
const PRIORITY_OPTIONS = ['', 'critical', 'high', 'medium', 'low']
const CATEGORY_OPTIONS = ['', 'billing', 'technical', 'account', 'shipping', 'product', 'refund', 'complaint', 'feature_request', 'other']

export function TicketFilters({ filters, onChange }: TicketFiltersProps) {
  const set = (key: keyof Filters) => (e: React.ChangeEvent<HTMLInputElement | HTMLSelectElement>) =>
    onChange({ ...filters, [key]: e.target.value })

  return (
    <div className="flex flex-wrap items-center gap-3">
      {/* Search */}
      <div className="relative flex-1 min-w-[200px]">
        <Search size={15} className="absolute left-3 top-1/2 -translate-y-1/2 text-muted-foreground" />
        <input
          className="w-full pl-9 pr-3 py-2 text-sm border border-border rounded-lg bg-white focus:outline-none focus:ring-2 focus:ring-primary/30"
          placeholder="Search tickets..."
          value={filters.search}
          onChange={set('search')}
        />
      </div>

      <SlidersHorizontal size={16} className="text-muted-foreground" />

      {/* Status */}
      <select
        className="text-sm border border-border rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-primary/30"
        value={filters.status}
        onChange={set('status')}
      >
        <option value="">All Statuses</option>
        <option value="open">Open</option>
        <option value="in_progress">In Progress</option>
        <option value="resolved">Resolved</option>
        <option value="closed">Closed</option>
      </select>

      {/* Priority */}
      <select
        className="text-sm border border-border rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-primary/30"
        value={filters.priority}
        onChange={set('priority')}
      >
        <option value="">All Priorities</option>
        <option value="critical">Critical</option>
        <option value="high">High</option>
        <option value="medium">Medium</option>
        <option value="low">Low</option>
      </select>

      {/* Category */}
      <select
        className="text-sm border border-border rounded-lg px-3 py-2 bg-white focus:outline-none focus:ring-2 focus:ring-primary/30"
        value={filters.category}
        onChange={set('category')}
      >
        <option value="">All Categories</option>
        <option value="billing">Billing</option>
        <option value="technical">Technical</option>
        <option value="account">Account</option>
        <option value="shipping">Shipping</option>
        <option value="product">Product</option>
        <option value="refund">Refund</option>
        <option value="complaint">Complaint</option>
        <option value="feature_request">Feature Request</option>
        <option value="other">Other</option>
      </select>
    </div>
  )
}
