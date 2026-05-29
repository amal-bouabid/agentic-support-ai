import { cn } from '@/lib/utils'
import { Loader2 } from 'lucide-react'

// ─── Spinner ──────────────────────────────────────────────────────────────────

interface SpinnerProps {
  size?: number
  className?: string
}

export function Spinner({ size = 20, className }: SpinnerProps) {
  return <Loader2 size={size} className={cn('animate-spin text-primary', className)} />
}

export function FullPageSpinner() {
  return (
    <div className="flex-1 flex items-center justify-center min-h-[400px]">
      <Spinner size={32} />
    </div>
  )
}

// ─── Skeleton ─────────────────────────────────────────────────────────────────

interface SkeletonProps {
  className?: string
}

export function Skeleton({ className }: SkeletonProps) {
  return (
    <div className={cn('animate-pulse rounded-lg bg-muted', className)} />
  )
}

export function TicketCardSkeleton() {
  return (
    <div className="bg-white rounded-xl border border-border p-4 space-y-3">
      <div className="flex justify-between">
        <Skeleton className="h-4 w-3/4" />
        <Skeleton className="h-5 w-16 rounded-full" />
      </div>
      <Skeleton className="h-3 w-1/2" />
      <div className="flex gap-3 pt-2 border-t border-border">
        <Skeleton className="h-3 w-20" />
        <Skeleton className="h-3 w-20 ml-auto" />
      </div>
    </div>
  )
}

export function TicketListSkeleton({ count = 6 }: { count?: number }) {
  return (
    <div className="grid grid-cols-1 md:grid-cols-2 xl:grid-cols-3 gap-4">
      {Array.from({ length: count }).map((_, i) => (
        <TicketCardSkeleton key={i} />
      ))}
    </div>
  )
}
