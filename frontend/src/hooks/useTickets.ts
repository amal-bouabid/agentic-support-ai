import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '@/lib/api'
import type { Ticket, TicketListItem, CreateTicketPayload, UpdateTicketPayload } from '@/types'

const TICKETS_KEY = 'tickets'

interface TicketFilters {
  status?: string
  priority?: string
  category?: string
  search?: string
}

export function useTickets(filters: TicketFilters = {}) {
  return useQuery<TicketListItem[]>({
    queryKey: [TICKETS_KEY, filters],
    queryFn: async () => {
      const params = new URLSearchParams()
      if (filters.status) params.set('status', filters.status)
      if (filters.priority) params.set('priority', filters.priority)
      if (filters.category) params.set('category', filters.category)
      if (filters.search) params.set('search', filters.search)
      const { data } = await api.get(`/tickets?${params}`)
      return data
    },
    staleTime: 30_000,
    refetchInterval: 60_000,
  })
}

export function useTicket(id: number | null) {
  return useQuery<Ticket>({
    queryKey: [TICKETS_KEY, id],
    queryFn: async () => {
      const { data } = await api.get(`/tickets/${id}`)
      return data
    },
    enabled: !!id,
  })
}

export function useCreateTicket() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async (payload: CreateTicketPayload) => {
      const { data } = await api.post('/tickets', payload)
      return data as Ticket
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: [TICKETS_KEY] }),
  })
}

export function useUpdateTicket() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async ({ id, ...payload }: UpdateTicketPayload & { id: number }) => {
      const { data } = await api.patch(`/tickets/${id}`, payload)
      return data as Ticket
    },
    onSuccess: (_, vars) => {
      qc.invalidateQueries({ queryKey: [TICKETS_KEY] })
      qc.invalidateQueries({ queryKey: [TICKETS_KEY, vars.id] })
    },
  })
}

export function useDeleteTicket() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async (id: number) => {
      await api.delete(`/tickets/${id}`)
    },
    onSuccess: () => qc.invalidateQueries({ queryKey: [TICKETS_KEY] }),
  })
}

export function useAddMessage() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async ({ ticketId, content, role = 'agent' }: { ticketId: number; content: string; role?: string }) => {
      const { data } = await api.post(`/tickets/${ticketId}/messages`, { content, role })
      return data
    },
    onSuccess: (_, vars) => qc.invalidateQueries({ queryKey: [TICKETS_KEY, vars.ticketId] }),
  })
}
