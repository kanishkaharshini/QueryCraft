import { BookOpen, ChevronDown, ChevronUp } from 'lucide-react';
import { useState } from 'react';

interface SqlExplanationProps {
  explanation: string;
}

function formatExplanation(text: string): React.ReactNode[] {
  // Split on double newlines (clause boundaries)
  const parts = text.split(/\n\n+/).filter(Boolean);
  return parts.map((part, i) => {
    // Bold the clause label (e.g. "SELECT:", "FROM:", etc.)
    const colonIdx = part.indexOf(':');
    if (colonIdx > 0 && colonIdx < 20) {
      const label = part.slice(0, colonIdx + 1);
      const rest = part.slice(colonIdx + 1).trim();
      return (
        <div key={i} className="text-sm text-qc-muted">
          <span className="font-mono font-semibold text-qc-orange text-xs">{label}</span>{' '}
          <span>{rest}</span>
        </div>
      );
    }
    return (
      <div key={i} className="text-sm text-qc-muted">
        {part}
      </div>
    );
  });
}

export function SqlExplanation({ explanation }: SqlExplanationProps) {
  const [expanded, setExpanded] = useState(true);

  if (!explanation) return null;

  return (
    <div className="rounded-xl border border-qc-border bg-qc-card overflow-hidden" data-testid="sql-explanation">
      <button
        className="flex items-center justify-between w-full px-4 py-3 border-b border-qc-border bg-qc-elevated hover:bg-qc-elevated/80 transition-colors"
        onClick={() => setExpanded(!expanded)}
      >
        <div className="flex items-center gap-2">
          <BookOpen size={14} className="text-qc-purple" />
          <span className="text-sm font-medium text-qc-text">SQL Explanation</span>
        </div>
        {expanded ? (
          <ChevronUp size={14} className="text-qc-muted" />
        ) : (
          <ChevronDown size={14} className="text-qc-muted" />
        )}
      </button>

      {expanded && (
        <div className="p-4 flex flex-col gap-3">
          {formatExplanation(explanation)}
        </div>
      )}
    </div>
  );
}
