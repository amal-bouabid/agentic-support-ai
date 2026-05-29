import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { ArrowLeft, Send, Loader2 } from 'lucide-react'
import { Header } from '@/components/layout/Header'
import { useCreateTicket } from '@/hooks/useTickets'

export default function NewTicket() {
  const navigate = useNavigate()
  const createTicket = useCreateTicket()
  const [form, setForm] = useState({
    title: '',
    description: '',
    customer_name: '',
    customer_email: '',
  })

  const set = (key: keyof typeof form) => (e: React.ChangeEvent<HTMLInputElement | HTMLTextAreaElement>) =>
    setForm((f) => ({ ...f, [key]: e.target.value }))

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    const ticket = await createTicket.mutateAsync(form)
    navigate(`/tickets/${ticket.id}`)
  }

  return (
    <div className="flex-1 flex flex-col">
      <Header
        title="New Ticket"
        subtitle="Create a new customer support ticket"
        actions={
          <button
            onClick={() => navigate(-1)}
            className="flex items-center gap-2 text-sm text-muted-foreground hover:text-foreground transition-colors"
          >
            <ArrowLeft size={16} />
            Back
          </button>
        }
      />

      <div className="flex-1 p-8 max-w-2xl animate-fade-in">
        <div className="bg-white rounded-xl border border-border p-7">
          <form onSubmit={handleSubmit} className="space-y-5">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-xs font-medium text-foreground mb-1.5">Customer Name</label>
                <input
                  type="text"
                  value={form.customer_name}
                  onChange={set('customer_name')}
                  className="w-full px-3 py-2.5 text-sm border border-border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary/30"
                  placeholder="John Doe"
                  required
                />
              </div>
              <div>
                <label className="block text-xs font-medium text-foreground mb-1.5">Customer Email</label>
                <input
                  type="email"
                  value={form.customer_email}
                  onChange={set('customer_email')}
                  className="w-full px-3 py-2.5 text-sm border border-border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary/30"
                  placeholder="john@example.com"
                  required
                />
              </div>
            </div>

            <div>
              <label className="block text-xs font-medium text-foreground mb-1.5">Ticket Title</label>
              <input
                type="text"
                value={form.title}
                onChange={set('title')}
                className="w-full px-3 py-2.5 text-sm border border-border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary/30"
                placeholder="Brief description of the issue..."
                minLength={5}
                required
              />
            </div>

            <div>
              <label className="block text-xs font-medium text-foreground mb-1.5">Description</label>
              <textarea
                value={form.description}
                onChange={set('description')}
                className="w-full px-3 py-2.5 text-sm border border-border rounded-lg focus:outline-none focus:ring-2 focus:ring-primary/30 resize-none min-h-[140px]"
                placeholder="Detailed description of the customer's issue, including steps to reproduce, error messages, etc."
                minLength={10}
                required
              />
            </div>

            {createTicket.error && (
              <p className="text-xs text-destructive bg-red-50 border border-red-200 rounded-lg px-3 py-2">
                Failed to create ticket. Please try again.
              </p>
            )}

            <div className="flex justify-end">
              <button
                type="submit"
                disabled={createTicket.isPending}
                className="flex items-center gap-2 px-6 py-2.5 bg-primary text-white text-sm font-semibold rounded-lg hover:bg-primary/90 transition-colors disabled:opacity-60"
              >
                {createTicket.isPending ? <Loader2 size={16} className="animate-spin" /> : <Send size={16} />}
                {createTicket.isPending ? 'Creating...' : 'Create Ticket'}
              </button>
            </div>
          </form>
        </div>
      </div>
    </div>
  )
}
