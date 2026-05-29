import { CheckCircle2, XCircle, Loader2, Brain, Search, MessageSquare, Cpu, ChevronDown, ChevronUp } from 'lucide-react'
import { useState } from 'react'
import { cn } from '@/lib/utils'
import type { AgentTrace } from '@/types'

const AGENT_META: Record<string, { label: string; icon: React.ElementType; color: string }> = {
  supervisor: { label: 'Supervisor', icon: Cpu, color: 'text-purple-600' },
  triage: { label: 'Triage Agent', icon: Brain, color: 'text-blue-600' },
  knowledge_retrieval: { label: 'Knowledge Retrieval', icon: Search, color: 'text-amber-600' },
  support: { label: 'Support Agent', icon: MessageSquare, color: 'text-emerald-600' },
}

interface AgentTraceProps {
  trace: AgentTrace
  isLoading?: boolean
}

export function AgentTracePanel({ trace, isLoading }: AgentTraceProps) {
  const [expanded, setExpanded] = useState(true)

  if (isLoading) {
    return (
      <div className="bg-accent/40 rounded-xl border border-accent p-4">
        <div className="flex items-center gap-3">
          <Loader2 size={18} className="animate-spin text-primary" />
          <span className="text-sm font-medium text-foreground">Running AI agents...</span>
        </div>
        <div className="mt-3 space-y-2">
          {['Triage Agent', 'Knowledge Retrieval', 'Support Agent'].map((name) => (
            <div key={name} className="flex items-center gap-2 text-xs text-muted-foreground">
              <div className="w-2 h-2 rounded-full bg-muted animate-pulse" />
              {name}
            </div>
          ))}
        </div>
      </div>
    )
  }

  const confidence = trace.confidence ? Math.round(trace.confidence * 100) : null

  return (
    <div className="bg-accent/30 rounded-xl border border-accent overflow-hidden">
      {/* Header */}
      <button
        onClick={() => setExpanded(!expanded)}
        className="w-full flex items-center justify-between px-4 py-3 hover:bg-accent/50 transition-colors"
      >
        <div className="flex items-center gap-2">
          <Cpu size={15} className="text-primary" />
          <span className="text-sm font-semibold text-foreground">Agent Trace</span>
          <span className="text-[10px] bg-primary/10 text-primary px-2 py-0.5 rounded-full font-medium">
            {trace.steps.length} steps · {trace.processing_ms}ms
          </span>
        </div>
        {expanded ? <ChevronUp size={15} /> : <ChevronDown size={15} />}
      </button>

      {expanded && (
        <div className="px-4 pb-4 space-y-3 animate-fade-in">
          {/* Steps */}
          {trace.steps.map((step, i) => {
            const meta = AGENT_META[step.agent] ?? { label: step.agent, icon: Cpu, color: 'text-slate-600' }
            const Icon = meta.icon
            return (
              <div key={i} className="flex items-start gap-3 p-3 bg-white rounded-lg border border-border">
                <div className={cn('mt-0.5', meta.color)}>
                  <Icon size={16} />
                </div>
                <div className="flex-1 min-w-0">
                  <div className="flex items-center gap-2 mb-1">
                    <span className={cn('text-xs font-semibold', meta.color)}>{meta.label}</span>
                    {step.status === 'success' ? (
                      <CheckCircle2 size={13} className="text-emerald-500" />
                    ) : (
                      <XCircle size={13} className="text-red-500" />
                    )}
                  </div>
                  {step.output && (
                    <div className="text-[11px] text-muted-foreground space-y-0.5">
                      {Object.entries(step.output).map(([k, v]) => (
                        <div key={k}>
                          <span className="font-medium capitalize">{k.replace(/_/g, ' ')}:</span>{' '}
                          {typeof v === 'object' ? JSON.stringify(v) : String(v)}
                        </div>
                      ))}
                    </div>
                  )}
                  {step.error && <p className="text-[11px] text-red-500">{step.error}</p>}
                </div>
              </div>
            )
          })}

          {/* Summary */}
          <div className="grid grid-cols-3 gap-2 pt-1">
            {confidence !== null && (
              <div className="bg-white rounded-lg border border-border p-2 text-center">
                <p className="text-xs text-muted-foreground">Confidence</p>
                <p className="text-sm font-bold text-foreground">{confidence}%</p>
              </div>
            )}
            <div className="bg-white rounded-lg border border-border p-2 text-center">
              <p className="text-xs text-muted-foreground">KB Docs</p>
              <p className="text-sm font-bold text-foreground">{trace.knowledge_docs}</p>
            </div>
            <div className="bg-white rounded-lg border border-border p-2 text-center">
              <p className="text-xs text-muted-foreground">Escalate</p>
              <p className={cn('text-sm font-bold', trace.requires_escalation ? 'text-red-600' : 'text-emerald-600')}>
                {trace.requires_escalation ? 'Yes' : 'No'}
              </p>
            </div>
          </div>

          {trace.triage_reasoning && (
            <div className="bg-white rounded-lg border border-border p-3">
              <p className="text-[10px] font-semibold text-muted-foreground uppercase tracking-wide mb-1">Triage Reasoning</p>
              <p className="text-xs text-foreground">{trace.triage_reasoning}</p>
            </div>
          )}
        </div>
      )}
    </div>
  )
}
