import { useState } from 'react'
import { Link } from 'react-router-dom'
import { Plus, Loader2, Inbox } from 'lucide-react'
import { Header } from '@/components/layout/Header'
import { TicketCard } from '@/components/tickets/TicketCard'
import { TicketFilters } from '@/components/tickets/TicketFilters'
import { useTickets } from '@/hooks/useTickets'

export default function Tickets() {
  const [filters, setFilters] = useState({ status: '', priority: '', category: '', search: '' })
  const { data: tickets, isLoading } = useTickets(filters)

  return (
    <div className="flex-1 flex flex-col">
      <Header
        title="Tickets"
        subtitle={tickets ? `${tickets.length} ticket${tickets.length !== 1 ? 's' : ''}` : ''}
        actions={
          <Link
            to="/tickets/new"
            className="flex items-center gap-2 px-4 py-2 bg-primary text-white text-sm font-medium rounded-lg hover:bg-primary/90 transition-colors"
          >
            <Plus size={16} />
            New Ticket
          </Link>
        }
      />

      <div className="flex-1 p-8 space-y-5 animate-fade-in">
        <TicketFilters filters={filters} onChange={setFilters} />

        {isLoading ? (
          <div className="flex items-center justify-center py-20">
            <Loader2 size={24} className="animate-spin text-primary" />
          </div>
        ) : tickets?.length === 0 ? (
          <div className="flex flex-col items-center justify-center py-20 text-center bg-white rounded-xl border border-border">
            <Inbox size={40} className="text-muted-foreground mb-3" />
            <p className="font-medium text-foreground mb-1">No tickets found</p>
            <p className="text-sm text-muted-foreground">Try adjusting your filters or create a new ticket</p>
          </div>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
            {tickets?.map((ticket) => (
              <TicketCard key={ticket.id} ticket={ticket} />
            ))}
          </div>
        )}
      </div>
    </div>
  )
}
