import { useState } from 'react'
import { CheckCircle2, Edit3, Send, X, Sparkles } from 'lucide-react'
import { cn } from '@/lib/utils'
import { useApproveResponse } from '@/hooks/useAgents'

interface ResponseEditorProps {
  ticketId: number
  aiResponse: string
  isApproved: boolean
  finalResponse: string | null
}

export function ResponseEditor({ ticketId, aiResponse, isApproved, finalResponse }: ResponseEditorProps) {
  const [editMode, setEditMode] = useState(false)
  const [editedResponse, setEditedResponse] = useState(aiResponse)
  const approve = useApproveResponse()

  const handleApprove = () => {
    approve.mutate({ ticketId, approved: true })
  }

  const handleApproveWithEdit = () => {
    approve.mutate({ ticketId, approved: true, modifiedResponse: editedResponse })
    setEditMode(false)
  }

  const handleReject = () => {
    approve.mutate({ ticketId, approved: false })
  }

  if (isApproved && finalResponse) {
    return (
      <div className="rounded-xl border border-emerald-200 bg-emerald-50 overflow-hidden">
        <div className="flex items-center gap-2 px-4 py-2.5 bg-emerald-100/60 border-b border-emerald-200">
          <CheckCircle2 size={15} className="text-emerald-600" />
          <span className="text-sm font-semibold text-emerald-800">Response Sent</span>
        </div>
        <div className="p-4 text-sm text-foreground whitespace-pre-wrap leading-relaxed">{finalResponse}</div>
      </div>
    )
  }

  return (
    <div className="rounded-xl border border-primary/20 bg-accent/30 overflow-hidden">
      {/* Header */}
      <div className="flex items-center justify-between px-4 py-2.5 bg-primary/5 border-b border-primary/20">
        <div className="flex items-center gap-2">
          <Sparkles size={15} className="text-primary" />
          <span className="text-sm font-semibold text-primary">AI Generated Response</span>
        </div>
        {!editMode && !isApproved && (
          <button
            onClick={() => setEditMode(true)}
            className="flex items-center gap-1.5 text-xs text-muted-foreground hover:text-foreground transition-colors"
          >
            <Edit3 size={13} />
            Edit
          </button>
        )}
      </div>

      {/* Response body */}
      <div className="p-4">
        {editMode ? (
          <textarea
            className="w-full text-sm text-foreground bg-white border border-border rounded-lg p-3 min-h-[160px] focus:outline-none focus:ring-2 focus:ring-primary/30 resize-none leading-relaxed"
            value={editedResponse}
            onChange={(e) => setEditedResponse(e.target.value)}
          />
        ) : (
          <p className="text-sm text-foreground whitespace-pre-wrap leading-relaxed">{aiResponse}</p>
        )}
      </div>

      {/* Actions */}
      {!isApproved && (
        <div className="flex items-center gap-2 px-4 py-3 bg-white/50 border-t border-border">
          {editMode ? (
            <>
              <button
                onClick={() => setEditMode(false)}
                className="flex items-center gap-1.5 px-3 py-1.5 text-xs text-muted-foreground hover:text-foreground border border-border rounded-lg transition-colors"
              >
                <X size={13} />
                Cancel
              </button>
              <button
                onClick={handleApproveWithEdit}
                disabled={approve.isPending}
                className="flex items-center gap-1.5 px-4 py-1.5 text-xs bg-primary text-white rounded-lg hover:bg-primary/90 transition-colors disabled:opacity-50 ml-auto"
              >
                <Send size={13} />
                Approve & Send Modified
              </button>
            </>
          ) : (
            <>
              <button
                onClick={handleReject}
                disabled={approve.isPending}
                className="flex items-center gap-1.5 px-3 py-1.5 text-xs text-red-600 hover:bg-red-50 border border-red-200 rounded-lg transition-colors"
              >
                <X size={13} />
                Reject
              </button>
              <button
                onClick={handleApprove}
                disabled={approve.isPending}
                className="flex items-center gap-1.5 px-4 py-1.5 text-xs bg-emerald-600 text-white rounded-lg hover:bg-emerald-700 transition-colors disabled:opacity-50 ml-auto"
              >
                <Send size={13} />
                {approve.isPending ? 'Sending...' : 'Approve & Send'}
              </button>
            </>
          )}
        </div>
      )}
    </div>
  )
}
