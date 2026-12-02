import { Download, AlertCircle, Ghost, Clock, Hash } from 'lucide-react';
import type { ExecuteQueryResponse } from '../../types';
import { formatExecutionTime, exportToCSV } from '../../utils/formatters';

interface QueryResultsProps {
  results: ExecuteQueryResponse | null;
  error: string | null;
  isLoading: boolean;
  databaseId: string;
}

export function QueryResults({ results, error, isLoading, databaseId }: QueryResultsProps) {
  if (isLoading) {
    return (
      <div className="rounded-xl border border-qc-border bg-qc-card">
        <div className="px-4 py-3 border-b border-qc-border bg-qc-elevated flex items-center gap-2">
          <div className="h-4 w-20 bg-qc-elevated rounded animate-pulse" />
        </div>
        <div className="p-8 flex flex-col items-center gap-3">
          <div className="relative w-8 h-8">
            <div className="absolute inset-0 rounded-full border-2 border-qc-orange/20" />
            <div className="absolute inset-0 rounded-full border-t-2 border-qc-orange animate-spin" />
          </div>
          <p className="text-sm text-qc-muted">Executing query...</p>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="rounded-xl border border-qc-error/40 bg-qc-card" data-testid="results-error">
        <div className="px-4 py-3 border-b border-qc-border bg-qc-elevated flex items-center gap-2">
          <AlertCircle size={14} className="text-red-400/60" />
          <span className="text-sm font-medium text-qc-text">Query Error</span>
        </div>
        <div className="p-4">
          <p className="text-sm text-red-400/80">{error}</p>
        </div>
      </div>
    );
  }

  if (!results) return null;

  if (results.row_count === 0) {
    return (
      <div className="rounded-xl border border-qc-border bg-qc-card" data-testid="results-empty">
        <ResultsHeader results={results} databaseId={databaseId} />
        <div className="p-10 flex flex-col items-center gap-3">
          <Ghost size={28} className="text-qc-muted/40 animate-float" />
          <p className="text-sm text-qc-muted">No rows returned</p>
          <p className="text-xs text-qc-muted/60">The query executed successfully but returned no data.</p>
        </div>
      </div>
    );
  }

  return (
    <div className="rounded-xl border border-qc-border bg-qc-card overflow-hidden" data-testid="results-table">
      <ResultsHeader results={results} databaseId={databaseId} />
      {/* Scrollable table */}
      <div className="overflow-x-auto max-h-80 overflow-y-auto">
        <table className="w-full text-xs font-mono">
          <thead>
            <tr className="border-b border-qc-border bg-qc-elevated sticky top-0">
              {results.columns.map((col) => (
                <th
                  key={col}
                  className="px-3 py-2 text-left text-qc-muted font-medium whitespace-nowrap"
                >
                  {col}
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {results.rows.map((row, rowIdx) => (
              <tr
                key={rowIdx}
                className="border-b border-qc-border/50 hover:bg-qc-elevated/40 transition-colors"
              >
                {row.map((cell, cellIdx) => (
                  <td
                    key={cellIdx}
                    className="px-3 py-2 text-qc-text/90 whitespace-nowrap max-w-48 truncate"
                    title={cell == null ? 'NULL' : String(cell)}
                  >
                    {cell == null ? (
                      <span className="text-qc-muted/40 italic">NULL</span>
                    ) : (
                      String(cell)
                    )}
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}

function ResultsHeader({
  results,
  databaseId,
}: {
  results: ExecuteQueryResponse;
  databaseId: string;
}) {
  const handleExport = () => {
    exportToCSV(results.columns, results.rows, `${databaseId}-query`);
  };

  return (
    <div className="flex items-center justify-between px-4 py-2.5 border-b border-qc-border bg-qc-elevated">
      <div className="flex items-center gap-4">
        <div className="flex items-center gap-1.5 text-xs text-qc-muted">
          <Hash size={11} />
          <span>
            {results.row_count} {results.row_count === 1 ? 'row' : 'rows'}
          </span>
        </div>
        <div className="flex items-center gap-1.5 text-xs text-qc-muted">
          <Clock size={11} />
          <span>{formatExecutionTime(results.execution_time_ms)}</span>
        </div>
      </div>
      <button
        onClick={handleExport}
        className="flex items-center gap-1.5 px-3 py-1.5 text-xs rounded-lg bg-qc-card border border-qc-border text-qc-muted hover:text-qc-text transition-colors"
        data-testid="export-csv-button"
      >
        <Download size={11} />
        Export CSV
      </button>
    </div>
  );
}
