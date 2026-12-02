import { Copy, RotateCcw, Trash2, Ghost, Clock, Check } from 'lucide-react';
import { useState } from 'react';
import type { QueryHistoryEntry } from '../../types';
import { formatTimestamp } from '../../utils/formatters';

interface QueryHistoryProps {
  entries: QueryHistoryEntry[];
  onReuse: (entry: QueryHistoryEntry) => void;
  onClear: () => void;
}

export function QueryHistory({ entries, onReuse, onClear }: QueryHistoryProps) {
  const [copiedId, setCopiedId] = useState<string | null>(null);

  const handleCopy = async (entry: QueryHistoryEntry) => {
    try {
      await navigator.clipboard.writeText(entry.sql);
      setCopiedId(entry.id);
      setTimeout(() => setCopiedId(null), 2000);
    } catch {
      // ignore
    }
  };

  if (entries.length === 0) {
    return (
      <div className="flex flex-col items-center py-20 gap-3" data-testid="history-empty">
        <Ghost size={32} className="text-qc-muted/30 animate-float" />
        <p className="text-sm text-qc-muted">No queries yet</p>
        <p className="text-xs text-qc-muted/60">
          Generate some SQL queries on the Dashboard to see them here.
        </p>
      </div>
    );
  }

  return (
    <div className="flex flex-col gap-3" data-testid="query-history">
      {/* Header */}
      <div className="flex items-center justify-between">
        <span className="text-xs text-qc-muted">{entries.length} {entries.length === 1 ? 'query' : 'queries'} this session</span>
        <button
          onClick={onClear}
          className="flex items-center gap-1.5 px-3 py-1.5 text-xs rounded-lg border border-qc-border text-qc-muted hover:text-red-400/70 hover:border-red-400/30 transition-colors"
          data-testid="clear-history-button"
        >
          <Trash2 size={11} />
          Clear History
        </button>
      </div>

      {/* Entries – most recent first */}
      {[...entries].reverse().map((entry) => (
        <div
          key={entry.id}
          className="rounded-xl border border-qc-border bg-qc-card overflow-hidden"
          data-testid="history-entry"
        >
          {/* Question */}
          <div className="px-4 py-3 border-b border-qc-border bg-qc-elevated">
            <div className="flex items-start justify-between gap-3">
              <p className="text-sm text-qc-text leading-snug">{entry.question}</p>
              <div className="flex items-center gap-1 flex-shrink-0">
                <span
                  className={`text-[10px] px-1.5 py-0.5 rounded-full border ${
                    entry.mode === 'ai'
                      ? 'border-qc-orange/30 text-qc-orange bg-qc-orange/5'
                      : 'border-qc-border text-qc-muted'
                  }`}
                >
                  {entry.mode === 'ai' ? 'AI' : 'Demo'}
                </span>
              </div>
            </div>
            <div className="flex items-center gap-3 mt-1.5">
              <span className="text-[10px] text-qc-muted capitalize">{entry.database_name}</span>
              <div className="flex items-center gap-1 text-[10px] text-qc-muted">
                <Clock size={9} />
                {formatTimestamp(entry.timestamp)}
              </div>
              {entry.executed && entry.row_count !== undefined && (
                <span className="text-[10px] text-qc-muted">
                  {entry.row_count} rows returned
                </span>
              )}
            </div>
          </div>

          {/* SQL preview */}
          <div className="px-4 py-3">
            <pre className="text-xs font-mono text-qc-muted/80 overflow-x-auto whitespace-pre-wrap break-all line-clamp-2">
              {entry.sql}
            </pre>
          </div>

          {/* Actions */}
          <div className="flex items-center gap-2 px-4 py-2 border-t border-qc-border/50">
            <button
              onClick={() => handleCopy(entry)}
              className="flex items-center gap-1.5 px-2.5 py-1.5 text-xs rounded-lg border border-qc-border text-qc-muted hover:text-qc-text transition-colors"
            >
              {copiedId === entry.id ? (
                <Check size={11} className="text-green-400" />
              ) : (
                <Copy size={11} />
              )}
              {copiedId === entry.id ? 'Copied' : 'Copy SQL'}
            </button>
            <button
              onClick={() => onReuse(entry)}
              className="flex items-center gap-1.5 px-2.5 py-1.5 text-xs rounded-lg border border-qc-orange/30 text-qc-orange hover:bg-qc-orange/10 transition-colors"
            >
              <RotateCcw size={11} />
              Reuse Question
            </button>
          </div>
        </div>
      ))}
    </div>
  );
}
