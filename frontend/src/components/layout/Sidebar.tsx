import { useState } from 'react';
import { NavLink } from 'react-router-dom';
import {
  LayoutDashboard,
  Database,
  History,
  Info,
  Menu,
  X,
  Zap,
  Ghost,
} from 'lucide-react';
import type { HealthResponse } from '../../types';

interface SidebarProps {
  health?: HealthResponse;
}

const navItems = [
  { to: '/', label: 'Dashboard', icon: LayoutDashboard, exact: true },
  { to: '/schema', label: 'Schema Explorer', icon: Database },
  { to: '/history', label: 'Query History', icon: History },
  { to: '/about', label: 'About', icon: Info },
];

export function Sidebar({ health }: SidebarProps) {
  const [mobileOpen, setMobileOpen] = useState(false);

  const isAI = health?.ai_mode === 'gemini';

  const NavItems = () => (
    <nav className="flex flex-col gap-1">
      {navItems.map(({ to, label, icon: Icon, exact }) => (
        <NavLink
          key={to}
          to={to}
          end={exact}
          onClick={() => setMobileOpen(false)}
          className={({ isActive }) =>
            `flex items-center gap-3 px-3 py-2.5 rounded-lg text-sm font-medium transition-colors ${
              isActive
                ? 'bg-qc-elevated text-qc-orange border border-qc-border'
                : 'text-qc-muted hover:text-qc-text hover:bg-qc-elevated'
            }`
          }
        >
          <Icon size={16} />
          {label}
        </NavLink>
      ))}
    </nav>
  );

  return (
    <>
      {/* Mobile toggle */}
      <button
        className="fixed top-4 left-4 z-50 md:hidden p-2 rounded-lg bg-qc-card border border-qc-border text-qc-muted"
        onClick={() => setMobileOpen(!mobileOpen)}
        aria-label="Toggle navigation"
      >
        {mobileOpen ? <X size={18} /> : <Menu size={18} />}
      </button>

      {/* Mobile overlay */}
      {mobileOpen && (
        <div
          className="fixed inset-0 bg-black/60 z-40 md:hidden"
          onClick={() => setMobileOpen(false)}
        />
      )}

      {/* Sidebar */}
      <aside
        className={`fixed left-0 top-0 h-full w-56 bg-qc-sidebar border-r border-qc-border flex flex-col z-40
          transition-transform duration-300
          ${mobileOpen ? 'translate-x-0' : '-translate-x-full md:translate-x-0'}`}
      >
        {/* Logo */}
        <div className="flex items-center gap-3 px-4 py-5 border-b border-qc-border">
          <div className="flex items-center justify-center w-8 h-8 rounded-lg bg-qc-elevated border border-qc-border">
            <Ghost size={16} className="text-qc-orange" />
          </div>
          <div>
            <div className="text-sm font-bold text-qc-text">QueryCraft</div>
            <div className="text-xs text-qc-muted">SQL Assistant</div>
          </div>
        </div>

        {/* Navigation */}
        <div className="flex-1 p-3 overflow-y-auto">
          <NavItems />
        </div>

        {/* AI Mode Badge */}
        <div className="p-3 border-t border-qc-border">
          <div
            className={`flex items-center gap-2 px-3 py-2 rounded-lg text-xs font-medium border ${
              isAI
                ? 'bg-qc-elevated border-qc-orange/30 text-qc-orange'
                : 'bg-qc-elevated border-qc-border text-qc-muted'
            }`}
          >
            <Zap size={12} className={isAI ? 'text-qc-orange' : 'text-qc-muted'} />
            {isAI ? `AI Mode · ${health?.model}` : 'Demo Mode'}
          </div>
        </div>
      </aside>
    </>
  );
}
