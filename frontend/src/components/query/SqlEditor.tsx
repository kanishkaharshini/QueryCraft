import { useState } from 'react';
import Editor from '@monaco-editor/react';
import { Copy, Check, Play, RefreshCw, Loader2 } from 'lucide-react';

interface SqlEditorProps {
  sql: string;
  onSqlChange: (sql: string) => void;
  onRun: () => void;
  onRegenerate: () => void;
  isRunning: boolean;
  isRegenerating: boolean;
}

export function SqlEditor({
  sql,
  onSqlChange,
  onRun,
  onRegenerate,
  isRunning,
  isRegenerating,
}: SqlEditorProps) {
  const [copied, setCopied] = useState(false);

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(sql);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    } catch {
      // Clipboard API might not be available in test environments
    }
  };

  return (
    <div className="rounded-xl border border-qc-border bg-qc-card overflow-hidden" data-testid="sql-editor">
      {/* Toolbar */}
      <div className="flex items-center justify-between px-4 py-2.5 border-b border-qc-border bg-qc-elevated">
        <span className="text-xs font-mono text-qc-muted">SQL Query</span>
        <div className="flex items-center gap-2">
          <button
            onClick={handleCopy}
            className="flex items-center gap-1.5 px-3 py-1.5 text-xs rounded-lg bg-qc-card border border-qc-border text-qc-muted hover:text-qc-text transition-colors"
            data-testid="copy-sql-button"
          >
            {copied ? <Check size={12} className="text-green-400" /> : <Copy size={12} />}
            {copied ? 'Copied' : 'Copy'}
          </button>

          <button
            onClick={onRegenerate}
            disabled={isRegenerating || isRunning}
            className="flex items-center gap-1.5 px-3 py-1.5 text-xs rounded-lg bg-qc-card border border-qc-border text-qc-muted hover:text-qc-text disabled:opacity-50 transition-colors"
          >
            <RefreshCw size={12} className={isRegenerating ? 'animate-spin' : ''} />
            Regenerate
          </button>

          <button
            onClick={onRun}
            disabled={isRunning || isRegenerating || !sql.trim()}
            className="flex items-center gap-1.5 px-3 py-1.5 text-xs rounded-lg bg-qc-orange text-white font-medium hover:bg-qc-orange/90 shadow-orange-glow-sm disabled:opacity-50 disabled:shadow-none transition-all"
            data-testid="run-query-button"
          >
            {isRunning ? (
              <>
                <Loader2 size={12} className="animate-spin" />
                Running...
              </>
            ) : (
              <>
                <Play size={12} />
                Run Query
              </>
            )}
          </button>
        </div>
      </div>

      {/* Monaco Editor */}
      <div className="h-40">
        <Editor
          language="sql"
          value={sql}
          onChange={(value) => onSqlChange(value || '')}
          theme="vs-dark"
          options={{
            minimap: { enabled: false },
            fontSize: 13,
            fontFamily: "'JetBrains Mono', 'Fira Code', monospace",
            lineNumbers: 'off',
            scrollBeyondLastLine: false,
            renderLineHighlight: 'none',
            overviewRulerLanes: 0,
            hideCursorInOverviewRuler: true,
            scrollbar: { vertical: 'hidden', horizontal: 'auto' },
            wordWrap: 'on',
            padding: { top: 12, bottom: 12 },
          }}
        />
      </div>
    </div>
  );
}
