import { Loader2, Inbox } from 'lucide-react'
import { TicketCard } from './TicketCard'
import type { TicketListItem } from '@/types'

interface TicketListProps {
  tickets: TicketListItem[] | undefined
  isLoading: boolean
  emptyMessage?: string
}

export function TicketList({ tickets, isLoading, emptyMessage = 'No tickets found' }: TicketListProps) {
  if (isLoading) {
    return (
      <div className="flex items-center justify-center py-20">
        <Loader2 size={28} className="animate-spin text-primary" />
      </div>
    )
  }

  if (!tickets || tickets.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-center bg-white rounded-xl border border-border">
        <div className="w-14 h-14 rounded-full bg-secondary flex items-center justify-center mb-4">
          <Inbox size={24} className="text-muted-foreground" />
        </div>
        <p className="font-semibold text-foreground mb-1">{emptyMessage}</p>
        <p className="text-sm text-muted-foreground">Try adjusting your filters or create a new ticket.</p>
      </div>
    )
  }

  return (
    <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
      {tickets.map((ticket) => (
        <TicketCard key={ticket.id} ticket={ticket} />
      ))}
    </div>
  )
}
