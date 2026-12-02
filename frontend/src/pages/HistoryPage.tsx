import { useState, useEffect, useCallback } from 'react';
import { useNavigate } from 'react-router-dom';
import { QueryHistory } from '../components/history/QueryHistory';
import type { QueryHistoryEntry } from '../types';

const HISTORY_KEY = 'qc_history';

export function HistoryPage() {
  const [entries, setEntries] = useState<QueryHistoryEntry[]>([]);
  const navigate = useNavigate();

  useEffect(() => {
    try {
      const stored = JSON.parse(localStorage.getItem(HISTORY_KEY) || '[]');
      setEntries(stored);
    } catch {
      setEntries([]);
    }
  }, []);

  const handleClear = useCallback(() => {
    localStorage.removeItem(HISTORY_KEY);
    setEntries([]);
  }, []);

  const handleReuse = useCallback((entry: QueryHistoryEntry) => {
    // Navigate to dashboard with question pre-filled (via state)
    navigate('/', { state: { reuseQuestion: entry.question } });
  }, [navigate]);

  return (
    <div className="max-w-3xl mx-auto flex flex-col gap-6 py-6 px-4">
      <div>
        <h2 className="text-xl font-semibold text-qc-text">Query History</h2>
        <p className="text-sm text-qc-muted mt-1">
          Queries generated this session. Stored locally in your browser.
        </p>
      </div>
      <QueryHistory entries={entries} onReuse={handleReuse} onClear={handleClear} />
    </div>
  );
}
