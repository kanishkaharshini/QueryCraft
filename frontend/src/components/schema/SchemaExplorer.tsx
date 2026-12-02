import { useQuery } from '@tanstack/react-query';
import { getSchema } from '../../services/api';
import { TableDetails } from './TableDetails';
import { Ghost, Loader2, AlertCircle } from 'lucide-react';
import { getErrorMessage } from '../../services/api';

interface SchemaExplorerProps {
  databaseId: string;
}

export function SchemaExplorer({ databaseId }: SchemaExplorerProps) {
  const { data, isLoading, error } = useQuery({
    queryKey: ['schema', databaseId],
    queryFn: () => getSchema(databaseId),
    staleTime: 60000,
  });

  if (isLoading) {
    return (
      <div className="flex flex-col items-center justify-center py-20 gap-3">
        <Loader2 size={24} className="text-qc-orange animate-spin" />
        <p className="text-sm text-qc-muted">Loading schema...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="flex flex-col items-center justify-center py-20 gap-3">
        <AlertCircle size={24} className="text-red-400/60" />
        <p className="text-sm text-qc-muted">{getErrorMessage(error)}</p>
      </div>
    );
  }

  if (!data) return null;

  return (
    <div className="flex flex-col gap-3">
      <div className="flex items-center justify-between">
        <h2 className="text-sm font-medium text-qc-muted">
          {data.database_name} · {data.tables.length} tables
        </h2>
      </div>
      {data.tables.length === 0 ? (
        <div className="flex flex-col items-center py-20 gap-3">
          <Ghost size={28} className="text-qc-muted/40 animate-float" />
          <p className="text-sm text-qc-muted">No tables found in this database.</p>
        </div>
      ) : (
        <div className="flex flex-col gap-2">
          {data.tables.map((table) => (
            <TableDetails key={table.name} table={table} />
          ))}
        </div>
      )}
    </div>
  );
}
