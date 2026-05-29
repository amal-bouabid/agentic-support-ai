import { Link, useLocation } from 'react-router-dom'
import { LayoutDashboard, Ticket, BarChart3, LogOut, Bot, Cpu } from 'lucide-react'
import { cn } from '@/lib/utils'
import { useAuthStore } from '@/store/authStore'
import { useLogout } from '@/hooks/useAuth'

const navItems = [
  { to: '/dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { to: '/tickets', label: 'Tickets', icon: Ticket },
  { to: '/analytics', label: 'Analytics', icon: BarChart3 },
]

export function Sidebar() {
  const { pathname } = useLocation()
  const { user } = useAuthStore()
  const logout = useLogout()

  return (
    <aside
      className="flex flex-col w-64 min-h-screen shrink-0"
      style={{ background: 'hsl(var(--sidebar-bg))' }}
    >
      {/* Logo */}
      <div className="flex items-center gap-3 px-5 py-5 border-b border-white/10">
        <div className="flex items-center justify-center w-9 h-9 rounded-xl bg-primary shadow-lg shadow-primary/30">
          <Bot size={18} className="text-white" />
        </div>
        <div>
          <p className="text-white font-semibold text-sm leading-tight">Agentic Support</p>
          <p className="text-white/40 text-xs">AI-Powered</p>
        </div>
      </div>

      {/* Nav */}
      <nav className="flex-1 px-3 py-4 space-y-1">
        {navItems.map(({ to, label, icon: Icon }) => (
          <Link
            key={to}
            to={to}
            className={cn('sidebar-link', pathname.startsWith(to) && 'active')}
          >
            <Icon size={18} />
            {label}
          </Link>
        ))}
      </nav>

      {/* AI Status */}
      <div className="mx-3 mb-3 p-3 rounded-xl bg-white/5 border border-white/10">
        <div className="flex items-center gap-2 mb-1">
          <Cpu size={14} className="text-emerald-400" />
          <span className="text-xs font-medium text-white/70">AI Agents</span>
          <span className="ml-auto flex items-center gap-1">
            <span className="w-1.5 h-1.5 rounded-full bg-emerald-400 animate-pulse" />
            <span className="text-[10px] text-emerald-400 font-medium">Online</span>
          </span>
        </div>
        <p className="text-[10px] text-white/40">LangGraph · RAG · GPT-4o-mini</p>
      </div>

      {/* User */}
      <div className="px-3 pb-4 pt-2 border-t border-white/10">
        <div className="flex items-center gap-3 px-2 py-2 mb-2">
          <div className="w-8 h-8 rounded-full bg-primary/30 flex items-center justify-center text-white font-semibold text-xs uppercase shrink-0">
            {user?.full_name?.[0] ?? 'A'}
          </div>
          <div className="overflow-hidden">
            <p className="text-white text-xs font-medium truncate">{user?.full_name}</p>
            <p className="text-white/40 text-[10px] capitalize">{user?.role}</p>
          </div>
        </div>
        <button
          onClick={logout}
          className="sidebar-link w-full hover:text-red-400"
        >
          <LogOut size={16} />
          Sign out
        </button>
      </div>
    </aside>
  )
}
