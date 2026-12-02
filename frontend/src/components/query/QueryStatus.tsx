import { Zap, AlertTriangle } from 'lucide-react';

interface QueryStatusProps {
  isGenerating: boolean;
  mode?: 'ai' | 'fallback';
  warnings?: string[];
}

export function QueryStatus({ isGenerating, mode, warnings }: QueryStatusProps) {
  if (isGenerating) {
    return (
      <div className="flex items-center gap-3 px-4 py-3 rounded-lg bg-qc-elevated border border-qc-orange/20">
        {/* Scanning animation */}
        <div className="relative w-5 h-5 flex-shrink-0">
          <div className="absolute inset-0 rounded-full border-2 border-qc-orange/30" />
          <div className="absolute inset-0 rounded-full border-t-2 border-qc-orange animate-spin" />
        </div>
        <div>
          <p className="text-sm text-qc-text font-medium">Generating SQL...</p>
          <p className="text-xs text-qc-muted">Analyzing your question and database schema</p>
        </div>
      </div>
    );
  }

  if (!mode) return null;

  return (
    <div className="flex flex-col gap-2">
      {/* Mode indicator */}
      <div
        className={`inline-flex items-center gap-2 px-3 py-1.5 rounded-full text-xs font-medium border w-fit ${
          mode === 'ai'
            ? 'bg-qc-elevated border-qc-orange/30 text-qc-orange'
            : 'bg-qc-elevated border-qc-border text-qc-muted'
        }`}
        data-testid="mode-indicator"
      >
        <Zap size={11} />
        {mode === 'ai' ? 'AI Generated' : 'Demo Mode'}
      </div>

      {/* Warnings */}
      {warnings && warnings.length > 0 && (
        <div className="flex flex-col gap-1">
          {warnings.map((warning, i) => (
            <div
              key={i}
              className="flex items-start gap-2 px-3 py-2 rounded-lg bg-qc-elevated border border-qc-warning/30 text-qc-muted text-xs"
            >
              <AlertTriangle size={12} className="text-yellow-500/60 mt-0.5 flex-shrink-0" />
              {warning}
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
