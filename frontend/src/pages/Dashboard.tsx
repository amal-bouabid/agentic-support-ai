import { Link } from 'react-router-dom'
import { Plus, ArrowRight, Loader2, AlertTriangle } from 'lucide-react'
import { Header } from '@/components/layout/Header'
import { TicketCard } from '@/components/tickets/TicketCard'
import { useTickets } from '@/hooks/useTickets'
import { useStats } from '@/hooks/useAgents'
import { useAuthStore } from '@/store/authStore'
import { cn } from '@/lib/utils'

export default function Dashboard() {
  const { user } = useAuthStore()
  const { data: recentTickets, isLoading } = useTickets({ status: 'open' })
  const { data: stats } = useStats()

  const kpis = stats
    ? [
        { label: 'Open', value: stats.open_tickets, color: 'text-blue-600', bg: 'bg-blue-50' },
        { label: 'In Progress', value: stats.in_progress_tickets, color: 'text-amber-600', bg: 'bg-amber-50' },
        { label: 'Resolved', value: stats.resolved_tickets, color: 'text-emerald-600', bg: 'bg-emerald-50' },
        { label: 'Total', value: stats.total_tickets, color: 'text-primary', bg: 'bg-accent' },
      ]
    : []

  return (
    <div className="flex-1 flex flex-col">
      <Header
        title={`Welcome back, ${user?.full_name?.split(' ')[0]} 👋`}
        subtitle="Here's what's happening with your support queue"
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

      <div className="flex-1 p-8 space-y-6 animate-fade-in">
        {/* KPIs */}
        {stats && (
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            {kpis.map((kpi) => (
              <div key={kpi.label} className={cn('rounded-xl p-5 border border-border', kpi.bg)}>
                <p className="text-xs font-medium text-muted-foreground mb-1">{kpi.label}</p>
                <p className={cn('text-3xl font-bold', kpi.color)}>{kpi.value}</p>
              </div>
            ))}
          </div>
        )}

        {/* Recent open tickets */}
        <div>
          <div className="flex items-center justify-between mb-4">
            <h2 className="text-base font-semibold text-foreground">Open Tickets</h2>
            <Link
              to="/tickets"
              className="flex items-center gap-1 text-sm text-primary hover:underline"
            >
              View all <ArrowRight size={14} />
            </Link>
          </div>

          {isLoading ? (
            <div className="flex items-center justify-center py-16">
              <Loader2 size={24} className="animate-spin text-primary" />
            </div>
          ) : recentTickets?.length === 0 ? (
            <div className="flex flex-col items-center justify-center py-16 text-center bg-white rounded-xl border border-border">
              <div className="w-12 h-12 rounded-full bg-emerald-50 flex items-center justify-center mb-3">
                <AlertTriangle size={20} className="text-emerald-500" />
              </div>
              <p className="font-medium text-foreground mb-1">No open tickets</p>
              <p className="text-sm text-muted-foreground">All tickets have been handled!</p>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
              {recentTickets?.slice(0, 6).map((ticket) => (
                <TicketCard key={ticket.id} ticket={ticket} />
              ))}
            </div>
          )}
        </div>

        {/* Avg resolution */}
        {stats && (
          <div className="bg-white rounded-xl border border-border p-5">
            <p className="text-sm text-muted-foreground mb-1">Average Resolution Time</p>
            <p className="text-2xl font-bold text-foreground">{stats.avg_resolution_time_hours.toFixed(1)} hours</p>
          </div>
        )}
      </div>
    </div>
  )
}
