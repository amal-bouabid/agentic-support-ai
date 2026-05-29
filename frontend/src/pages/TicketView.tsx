import { useParams, useNavigate } from 'react-router-dom'
import { ArrowLeft, Bot, Send, Loader2, User, Clock, Tag, AlertCircle, Trash2 } from 'lucide-react'
import { useState } from 'react'
import { Header } from '@/components/layout/Header'
import { AgentTracePanel } from '@/components/agents/AgentTrace'
import { ResponseEditor } from '@/components/agents/ResponseEditor'
import { useTicket, useUpdateTicket, useAddMessage, useDeleteTicket } from '@/hooks/useTickets'
import { useRunAgent } from '@/hooks/useAgents'
import { cn, STATUS_CONFIG, PRIORITY_CONFIG, CATEGORY_LABELS, SENTIMENT_CONFIG, formatDate, timeAgo } from '@/lib/utils'
import type { MessageRole } from '@/types'

const ROLE_STYLES: Record<MessageRole | string, string> = {
  customer: 'bg-slate-100 text-foreground',
  agent: 'bg-primary text-white ml-auto',
  ai: 'bg-accent border border-accent-foreground/10 text-foreground',
  system: 'bg-amber-50 border border-amber-200 text-amber-800 text-xs text-center mx-auto',
}

export default function TicketView() {
  const { id } = useParams<{ id: string }>()
  const navigate = useNavigate()
  const ticketId = Number(id)
  const { data: ticket, isLoading } = useTicket(ticketId)
  const updateTicket = useUpdateTicket()
  const addMessage = useAddMessage()
  const runAgent = useRunAgent()
  const deleteTicket = useDeleteTicket()
  const [reply, setReply] = useState('')
  const [isAgentRunning, setIsAgentRunning] = useState(false)

  const handleRunAgent = async () => {
    setIsAgentRunning(true)
    try {
      await runAgent.mutateAsync(ticketId)
    } finally {
      setIsAgentRunning(false)
    }
  }

  const handleSendReply = async () => {
    if (!reply.trim()) return
    await addMessage.mutateAsync({ ticketId, content: reply, role: 'agent' })
    setReply('')
  }

  const handleStatusChange = (status: string) => {
    updateTicket.mutate({ id: ticketId, status: status as any })
  }

  const handleDelete = async () => {
    if (!confirm('Delete this ticket?')) return
    await deleteTicket.mutateAsync(ticketId)
    navigate('/tickets')
  }

  if (isLoading) {
    return (
      <div className="flex-1 flex items-center justify-center">
        <Loader2 size={28} className="animate-spin text-primary" />
      </div>
    )
  }

  if (!ticket) {
    return (
      <div className="flex-1 flex flex-col items-center justify-center text-center">
        <AlertCircle size={40} className="text-muted-foreground mb-3" />
        <p className="font-medium">Ticket not found</p>
      </div>
    )
  }

  const status = STATUS_CONFIG[ticket.status] ?? STATUS_CONFIG.open
  const priority = PRIORITY_CONFIG[ticket.priority] ?? PRIORITY_CONFIG.medium
  const sentiment = ticket.sentiment ? SENTIMENT_CONFIG[ticket.sentiment] : null

  return (
    <div className="flex-1 flex flex-col">
      <Header
        title={`#${ticket.id} — ${ticket.title}`}
        actions={
          <div className="flex items-center gap-2">
            <button
              onClick={handleDelete}
              className="p-2 rounded-lg text-muted-foreground hover:text-destructive hover:bg-red-50 transition-colors"
            >
              <Trash2 size={16} />
            </button>
            <select
              className="text-sm border border-border rounded-lg px-3 py-1.5 bg-white"
              value={ticket.status}
              onChange={(e) => handleStatusChange(e.target.value)}
            >
              <option value="open">Open</option>
              <option value="in_progress">In Progress</option>
              <option value="resolved">Resolved</option>
              <option value="closed">Closed</option>
            </select>
          </div>
        }
      />

      <div className="flex-1 p-6 grid grid-cols-1 xl:grid-cols-3 gap-6 animate-fade-in overflow-auto">
        {/* LEFT: conversation + reply */}
        <div className="xl:col-span-2 flex flex-col gap-5">
          {/* Meta */}
          <div className="bg-white rounded-xl border border-border p-5">
            <h2 className="font-semibold text-foreground mb-3">{ticket.title}</h2>
            <p className="text-sm text-muted-foreground leading-relaxed mb-4">{ticket.description}</p>
            <div className="flex flex-wrap gap-3 text-xs">
              <span className="flex items-center gap-1.5 text-muted-foreground">
                <User size={13} /> {ticket.customer_name} · {ticket.customer_email}
              </span>
              <span className={cn('status-badge border', status.bg, status.color)}>{status.label}</span>
              <span className={cn('flex items-center gap-1.5 font-medium', priority.color)}>
                <span className={cn('priority-dot', priority.dot)} />{priority.label}
              </span>
              {ticket.category && (
                <span className="flex items-center gap-1.5 text-muted-foreground">
                  <Tag size={13} /> {CATEGORY_LABELS[ticket.category] ?? ticket.category}
                </span>
              )}
              {sentiment && <span>{sentiment.emoji} {sentiment.label}</span>}
              <span className="flex items-center gap-1.5 text-muted-foreground ml-auto">
                <Clock size={13} /> {timeAgo(ticket.created_at)}
              </span>
            </div>
          </div>

          {/* Messages */}
          <div className="bg-white rounded-xl border border-border p-5">
            <h3 className="text-sm font-semibold text-foreground mb-4">Conversation</h3>
            <div className="space-y-3 max-h-[360px] overflow-y-auto pr-1">
              {ticket.messages.length === 0 ? (
                <p className="text-sm text-muted-foreground text-center py-6">No messages yet</p>
              ) : (
                ticket.messages.map((msg) => (
                  <div key={msg.id} className={cn('max-w-[85%] rounded-xl px-4 py-3 text-sm', ROLE_STYLES[msg.role] ?? ROLE_STYLES.system)}>
                    {msg.role !== 'system' && (
                      <p className="text-[10px] font-semibold uppercase tracking-wide mb-1 opacity-60">
                        {msg.author_name ?? msg.role}
                      </p>
                    )}
                    <p className="leading-relaxed whitespace-pre-wrap">{msg.content}</p>
                    <p className="text-[10px] opacity-50 mt-1.5">{formatDate(msg.created_at)}</p>
                  </div>
                ))
              )}
            </div>
          </div>

          {/* AI Response editor */}
          {ticket.ai_response && (
            <ResponseEditor
              ticketId={ticket.id}
              aiResponse={ticket.ai_response}
              isApproved={ticket.ai_response_approved}
              finalResponse={ticket.final_response}
            />
          )}

          {/* Reply box */}
          {ticket.status !== 'resolved' && (
            <div className="bg-white rounded-xl border border-border p-4">
              <textarea
                className="w-full text-sm border border-border rounded-lg p-3 min-h-[100px] focus:outline-none focus:ring-2 focus:ring-primary/30 resize-none mb-3"
                placeholder="Write a reply..."
                value={reply}
                onChange={(e) => setReply(e.target.value)}
              />
              <div className="flex justify-end">
                <button
                  onClick={handleSendReply}
                  disabled={!reply.trim() || addMessage.isPending}
                  className="flex items-center gap-2 px-4 py-2 bg-primary text-white text-sm font-medium rounded-lg hover:bg-primary/90 transition-colors disabled:opacity-50"
                >
                  <Send size={15} />
                  {addMessage.isPending ? 'Sending...' : 'Send Reply'}
                </button>
              </div>
            </div>
          )}
        </div>

        {/* RIGHT: agent panel */}
        <div className="flex flex-col gap-5">
          {/* Run Agent CTA */}
          {!ticket.ai_response && ticket.status !== 'resolved' && (
            <div className="bg-white rounded-xl border border-border p-5 text-center">
              <div className="w-12 h-12 rounded-full bg-accent flex items-center justify-center mx-auto mb-3">
                <Bot size={22} className="text-primary" />
              </div>
              <p className="font-semibold text-foreground mb-1">Run AI Agents</p>
              <p className="text-xs text-muted-foreground mb-4">
                Triage, retrieve knowledge, and generate a response automatically
              </p>
              <button
                onClick={handleRunAgent}
                disabled={isAgentRunning}
                className="w-full flex items-center justify-center gap-2 py-2.5 bg-primary text-white text-sm font-semibold rounded-lg hover:bg-primary/90 transition-colors disabled:opacity-60"
              >
                {isAgentRunning ? <Loader2 size={16} className="animate-spin" /> : <Bot size={16} />}
                {isAgentRunning ? 'Agents running...' : 'Run AI Agents'}
              </button>
            </div>
          )}

          {/* Agent Trace */}
          {(isAgentRunning || ticket.agent_trace) && (
            <AgentTracePanel
              trace={ticket.agent_trace!}
              isLoading={isAgentRunning && !ticket.agent_trace}
            />
          )}

          {/* Ticket info */}
          <div className="bg-white rounded-xl border border-border p-5 space-y-3">
            <h3 className="text-sm font-semibold text-foreground">Ticket Info</h3>
            {[
              { label: 'Created', value: formatDate(ticket.created_at) },
              { label: 'Updated', value: timeAgo(ticket.updated_at) },
              { label: 'Status', value: status.label },
              { label: 'Priority', value: priority.label },
              ...(ticket.category ? [{ label: 'Category', value: CATEGORY_LABELS[ticket.category] }] : []),
              ...(ticket.resolved_at ? [{ label: 'Resolved', value: formatDate(ticket.resolved_at) }] : []),
            ].map(({ label, value }) => (
              <div key={label} className="flex justify-between text-xs">
                <span className="text-muted-foreground">{label}</span>
                <span className="font-medium text-foreground">{value}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
