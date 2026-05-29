import { Header } from '@/components/layout/Header'
import { StatsDashboard } from '@/components/stats/StatsDashboard'

export default function Analytics() {
  return (
    <div className="flex-1 flex flex-col">
      <Header title="Analytics" subtitle="Support metrics and performance overview" />
      <div className="flex-1 p-8 animate-fade-in">
        <StatsDashboard />
      </div>
    </div>
  )
}
