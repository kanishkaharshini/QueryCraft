import { Settings, Ghost } from 'lucide-react';

interface HeaderProps {
  title: string;
  subtitle?: string;
}

export function Header({ title, subtitle }: HeaderProps) {
  return (
    <header className="flex items-center justify-between px-6 py-4 border-b border-qc-border bg-qc-bg">
      {/* Page title */}
      <div className="flex items-center gap-3 ml-10 md:ml-0">
        <Ghost size={20} className="text-qc-orange md:hidden" />
        <div>
          <h1 className="text-lg font-semibold text-qc-text">{title}</h1>
          {subtitle && <p className="text-xs text-qc-muted">{subtitle}</p>}
        </div>
      </div>

      {/* Settings icon */}
      <button
        className="p-2 rounded-lg text-qc-muted hover:text-qc-text hover:bg-qc-elevated transition-colors"
        aria-label="Settings"
        title="Settings"
      >
        <Settings size={16} />
      </button>
    </header>
  );
}
