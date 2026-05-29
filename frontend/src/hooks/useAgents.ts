import { useQuery, useMutation, useQueryClient } from '@tanstack/react-query'
import api from '@/lib/api'
import type { AgentRunResponse, Stats } from '@/types'

export function useRunAgent() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async (ticketId: number): Promise<AgentRunResponse> => {
      const { data } = await api.post('/agents/run', { ticket_id: ticketId })
      return data
    },
    onSuccess: (_, ticketId) => {
      qc.invalidateQueries({ queryKey: ['tickets'] })
      qc.invalidateQueries({ queryKey: ['tickets', ticketId] })
    },
  })
}

export function useApproveResponse() {
  const qc = useQueryClient()
  return useMutation({
    mutationFn: async ({
      ticketId,
      approved,
      modifiedResponse,
    }: {
      ticketId: number
      approved: boolean
      modifiedResponse?: string
    }) => {
      const { data } = await api.post('/agents/approve', {
        ticket_id: ticketId,
        approved,
        modified_response: modifiedResponse,
      })
      return data
    },
    onSuccess: (_, vars) => {
      qc.invalidateQueries({ queryKey: ['tickets'] })
      qc.invalidateQueries({ queryKey: ['tickets', vars.ticketId] })
    },
  })
}

export function useStats() {
  return useQuery<Stats>({
    queryKey: ['stats'],
    queryFn: async () => {
      const { data } = await api.get('/stats')
      return data
    },
    staleTime: 60_000,
    refetchInterval: 120_000,
  })
}
