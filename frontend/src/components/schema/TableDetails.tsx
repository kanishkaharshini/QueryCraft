import { useState } from 'react';
import { ChevronRight, ChevronDown, Key, Link } from 'lucide-react';
import type { TableInfo } from '../../types';

interface TableDetailsProps {
  table: TableInfo;
}

export function TableDetails({ table }: TableDetailsProps) {
  const [expanded, setExpanded] = useState(false);

  return (
    <div className="rounded-xl border border-qc-border bg-qc-card overflow-hidden" data-testid="table-card">
      {/* Header */}
      <button
        className="flex items-center justify-between w-full px-4 py-3 hover:bg-qc-elevated/50 transition-colors text-left"
        onClick={() => setExpanded(!expanded)}
      >
        <div className="flex items-center gap-3">
          {expanded ? (
            <ChevronDown size={14} className="text-qc-muted" />
          ) : (
            <ChevronRight size={14} className="text-qc-muted" />
          )}
          <span className="font-mono text-sm font-medium text-qc-text">{table.name}</span>
          <span className="text-xs text-qc-muted">
            {table.columns.length} columns
          </span>
        </div>
        <span className="text-xs text-qc-muted bg-qc-elevated px-2 py-0.5 rounded-full border border-qc-border">
          {table.row_count} rows
        </span>
      </button>

      {/* Columns */}
      {expanded && (
        <div className="border-t border-qc-border">
          <table className="w-full text-xs">
            <thead>
              <tr className="bg-qc-elevated border-b border-qc-border">
                <th className="px-4 py-2 text-left text-qc-muted font-medium">Column</th>
                <th className="px-4 py-2 text-left text-qc-muted font-medium">Type</th>
                <th className="px-4 py-2 text-left text-qc-muted font-medium">Flags</th>
                <th className="px-4 py-2 text-left text-qc-muted font-medium">References</th>
              </tr>
            </thead>
            <tbody>
              {table.columns.map((col) => (
                <tr key={col.name} className="border-b border-qc-border/40 hover:bg-qc-elevated/30">
                  <td className="px-4 py-2 font-mono text-qc-text">{col.name}</td>
                  <td className="px-4 py-2 font-mono text-qc-purple">{col.type}</td>
                  <td className="px-4 py-2">
                    <div className="flex gap-1 flex-wrap">
                      {col.primary_key && (
                        <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded bg-qc-orange/15 border border-qc-orange/30 text-qc-orange text-[10px]">
                          <Key size={9} />
                          PK
                        </span>
                      )}
                      {!col.nullable && !col.primary_key && (
                        <span className="px-1.5 py-0.5 rounded bg-qc-elevated border border-qc-border text-qc-muted text-[10px]">
                          NOT NULL
                        </span>
                      )}
                    </div>
                  </td>
                  <td className="px-4 py-2">
                    {col.foreign_key && (
                      <span className="inline-flex items-center gap-1 px-1.5 py-0.5 rounded bg-qc-purple/15 border border-qc-purple/30 text-qc-purple text-[10px]">
                        <Link size={9} />
                        {col.foreign_key.table}.{col.foreign_key.column}
                      </span>
                    )}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}
    </div>
  );
}
