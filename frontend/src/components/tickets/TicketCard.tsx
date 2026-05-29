import { Link } from 'react-router-dom'
import { Clock, User, Tag } from 'lucide-react'
import { cn, STATUS_CONFIG, PRIORITY_CONFIG, CATEGORY_LABELS, SENTIMENT_CONFIG, timeAgo } from '@/lib/utils'
import type { TicketListItem } from '@/types'

interface TicketCardProps {
  ticket: TicketListItem
}

export function TicketCard({ ticket }: TicketCardProps) {
  const status = STATUS_CONFIG[ticket.status] ?? STATUS_CONFIG.open
  const priority = PRIORITY_CONFIG[ticket.priority] ?? PRIORITY_CONFIG.medium
  const sentiment = ticket.sentiment ? SENTIMENT_CONFIG[ticket.sentiment] : null

  return (
    <Link to={`/tickets/${ticket.id}`}>
      <div className={cn('bg-white rounded-xl border p-4 card-hover cursor-pointer', 'hover:border-primary/30')}>
        <div className="flex items-start justify-between gap-3 mb-3">
          <div className="flex-1 min-w-0">
            <p className="font-medium text-sm text-foreground truncate">{ticket.title}</p>
            <p className="text-xs text-muted-foreground mt-0.5">#{ticket.id}</p>
          </div>
          <span className={cn('status-badge border shrink-0', status.bg, status.color)}>
            {status.label}
          </span>
        </div>

        <div className="flex items-center gap-4 text-xs text-muted-foreground">
          <span className="flex items-center gap-1.5">
            <User size={12} />
            {ticket.customer_name}
          </span>
          {ticket.category && (
            <span className="flex items-center gap-1.5">
              <Tag size={12} />
              {CATEGORY_LABELS[ticket.category] ?? ticket.category}
            </span>
          )}
          <span className="flex items-center gap-1.5 ml-auto">
            <Clock size={12} />
            {timeAgo(ticket.created_at)}
          </span>
        </div>

        <div className="flex items-center gap-2 mt-3 pt-3 border-t border-border">
          <span className={cn('flex items-center gap-1.5 text-xs font-medium', priority.color)}>
            <span className={cn('priority-dot', priority.dot)} />
            {priority.label}
          </span>
          {sentiment && (
            <span className="ml-auto text-xs">
              {sentiment.emoji} {sentiment.label}
            </span>
          )}
        </div>
      </div>
    </Link>
  )
}
