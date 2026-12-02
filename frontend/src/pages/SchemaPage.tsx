import { useState } from 'react';
import { Database, ChevronDown } from 'lucide-react';
import { SchemaExplorer } from '../components/schema/SchemaExplorer';

const DATABASES = [
  { id: 'university', name: 'University Database' },
  { id: 'company', name: 'Company Database' },
];

export function SchemaPage() {
  const [databaseId, setDatabaseId] = useState('university');

  return (
    <div className="max-w-3xl mx-auto flex flex-col gap-6 py-6 px-4">
      <div className="flex items-center justify-between flex-wrap gap-4">
        <div>
          <h2 className="text-xl font-semibold text-qc-text">Schema Explorer</h2>
          <p className="text-sm text-qc-muted mt-1">Browse tables, columns, and relationships.</p>
        </div>

        {/* Database picker */}
        <div className="relative flex items-center gap-2 px-3 py-2 rounded-lg bg-qc-card border border-qc-border text-sm">
          <Database size={14} className="text-qc-orange" />
          <select
            value={databaseId}
            onChange={(e) => setDatabaseId(e.target.value)}
            className="bg-transparent text-qc-text focus:outline-none cursor-pointer pr-5 appearance-none"
            aria-label="Select database for schema explorer"
          >
            {DATABASES.map((db) => (
              <option key={db.id} value={db.id} className="bg-qc-card">
                {db.name}
              </option>
            ))}
          </select>
          <ChevronDown size={12} className="text-qc-muted pointer-events-none absolute right-3" />
        </div>
      </div>

      <SchemaExplorer databaseId={databaseId} />
    </div>
  );
}
