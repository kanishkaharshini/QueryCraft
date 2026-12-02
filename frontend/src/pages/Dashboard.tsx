import { useState, useCallback, useEffect } from 'react';
import { useQuery } from '@tanstack/react-query';
import { Ghost, Database, ChevronDown, AlertCircle } from 'lucide-react';
import { getDatabases } from '../services/api';
import { QueryInput } from '../components/query/QueryInput';
import { ExampleQuestions } from '../components/query/ExampleQuestions';
import { QueryStatus } from '../components/query/QueryStatus';
import { SqlEditor } from '../components/query/SqlEditor';
import { SqlExplanation } from '../components/query/SqlExplanation';
import { QueryResults } from '../components/query/QueryResults';
import { useQueryGenerator } from '../hooks/useQueryGenerator';
import { useQueryExecutor } from '../hooks/useQueryExecutor';
import type { GenerateQueryResponse, ExecuteQueryResponse, QueryHistoryEntry } from '../types';
import { generateId } from '../utils/formatters';

const HISTORY_KEY = 'qc_history';

function loadHistory(): QueryHistoryEntry[] {
  try {
    return JSON.parse(localStorage.getItem(HISTORY_KEY) || '[]');
  } catch {
    return [];
  }
}

function saveHistory(entries: QueryHistoryEntry[]): void {
  localStorage.setItem(HISTORY_KEY, JSON.stringify(entries.slice(-50)));
}

interface DatabaseSelectorProps {
  databaseId: string;
  onChange: (id: string) => void;
  disabled?: boolean;
}

function DatabaseSelector({ databaseId, onChange, disabled }: DatabaseSelectorProps) {
  const { data: databases, isLoading } = useQuery({
    queryKey: ['databases'],
    queryFn: getDatabases,
    staleTime: Infinity,
  });

  const current = databases?.find((db) => db.id === databaseId);

  return (
    <div className="relative inline-block">
      <div className="flex items-center gap-2 px-3 py-2 rounded-lg bg-qc-card border border-qc-border text-sm">
        <Database size={14} className="text-qc-orange" />
        <select
          value={databaseId}
          onChange={(e) => onChange(e.target.value)}
          disabled={disabled || isLoading}
          className="bg-transparent text-qc-text focus:outline-none cursor-pointer pr-6 appearance-none"
          data-testid="database-selector"
          aria-label="Select database"
        >
          {databases?.map((db) => (
            <option key={db.id} value={db.id} className="bg-qc-card">
              {db.name}
            </option>
          ))}
        </select>
        <ChevronDown size={12} className="text-qc-muted pointer-events-none absolute right-3" />
      </div>
      {current && (
        <div className="mt-1 text-xs text-qc-muted">
          {current.table_count} tables
        </div>
      )}
    </div>
  );
}

interface DashboardProps {
  initialQuestion?: string;
  onInitialQuestionConsumed?: () => void;
}

export function Dashboard({ initialQuestion, onInitialQuestionConsumed }: DashboardProps) {
  const [databaseId, setDatabaseId] = useState('university');
  const [question, setQuestion] = useState('');
  const [currentQuestion, setCurrentQuestion] = useState('');
  const [currentSql, setCurrentSql] = useState('');
  const [currentGenResult, setCurrentGenResult] = useState<GenerateQueryResponse | null>(null);
  const [executeResult, setExecuteResult] = useState<ExecuteQueryResponse | null>(null);
  const [executeError, setExecuteError] = useState<string | null>(null);

  // Consume initialQuestion from history reuse
  useEffect(() => {
    if (initialQuestion) {
      setQuestion(initialQuestion);
      onInitialQuestionConsumed?.();
    }
  }, [initialQuestion, onInitialQuestionConsumed]);

  const { generate, isLoading: isGenerating, error: genError } = useQueryGenerator(
    (data) => {
      setCurrentGenResult(data);
      setCurrentSql(data.sql);
      setExecuteResult(null);
      setExecuteError(null);

      // Add to history
      const entry: QueryHistoryEntry = {
        id: generateId(),
        question: currentQuestion,
        sql: data.sql,
        database_id: databaseId,
        database_name: databaseId === 'university' ? 'University Database' : 'Company Database',
        timestamp: new Date().toISOString(),
        mode: data.mode,
        executed: false,
      };
      const history = loadHistory();
      saveHistory([...history, entry]);
    }
  );

  const { execute, isLoading: isExecuting, error: execError } = useQueryExecutor(
    (data) => {
      setExecuteResult(data);
      setExecuteError(null);

      // Update history entry with execution result
      const history = loadHistory();
      const updated = [...history];
      const lastIdx = updated.length - 1;
      if (lastIdx >= 0 && updated[lastIdx].question === currentQuestion) {
        updated[lastIdx] = { ...updated[lastIdx], executed: true, row_count: data.row_count };
        saveHistory(updated);
      }
    }
  );

  const handleGenerate = useCallback(
    (q: string) => {
      setCurrentQuestion(q);
      setCurrentGenResult(null);
      setCurrentSql('');
      setExecuteResult(null);
      setExecuteError(null);
      generate({ database_id: databaseId, question: q });
    },
    [databaseId, generate]
  );

  const handleRun = useCallback(() => {
    if (currentSql) {
      setExecuteResult(null);
      setExecuteError(null);
      execute({ database_id: databaseId, sql: currentSql });
    }
  }, [currentSql, databaseId, execute]);

  const handleRegenerate = useCallback(() => {
    if (currentQuestion) {
      handleGenerate(currentQuestion);
    }
  }, [currentQuestion, handleGenerate]);

  const handleDatabaseChange = (id: string) => {
    setDatabaseId(id);
    setCurrentGenResult(null);
    setCurrentSql('');
    setExecuteResult(null);
    setExecuteError(null);
  };

  return (
    <div className="max-w-3xl mx-auto flex flex-col gap-6 py-6 px-4">
      {/* Welcome */}
      <div className="flex flex-col gap-1">
        <h2 className="text-2xl font-semibold text-qc-text">What would you like to know?</h2>
        <p className="text-sm text-qc-muted">Ask your database anything. No SQL knowledge required.</p>
      </div>

      {/* Database selector */}
      <DatabaseSelector
        databaseId={databaseId}
        onChange={handleDatabaseChange}
        disabled={isGenerating || isExecuting}
      />

      {/* Input */}
      <div className="flex flex-col gap-4">
        <QueryInput
          onGenerate={handleGenerate}
          isLoading={isGenerating}
          disabled={isExecuting}
          initialValue={question}
        />
        <ExampleQuestions
          databaseId={databaseId}
          onSelect={(q) => {
            setQuestion(q);
            handleGenerate(q);
          }}
          disabled={isGenerating || isExecuting}
        />
      </div>

      {/* Generation error */}
      {genError && !isGenerating && (
        <div className="flex items-start gap-2 px-4 py-3 rounded-xl bg-qc-card border border-red-500/30 text-red-400/80 text-sm">
          <AlertCircle size={15} className="mt-0.5 flex-shrink-0" />
          {genError}
        </div>
      )}

      {/* Status */}
      <QueryStatus
        isGenerating={isGenerating}
        mode={currentGenResult?.mode}
        warnings={currentGenResult?.warnings}
      />

      {/* Empty state: ghost */}
      {!isGenerating && !currentSql && !genError && (
        <div className="flex flex-col items-center py-12 gap-3 opacity-30">
          <Ghost size={36} className="text-qc-orange animate-float" />
          <p className="text-sm text-qc-muted">Your generated query will appear here</p>
        </div>
      )}

      {/* SQL Editor */}
      {currentSql && !isGenerating && (
        <>
          <SqlEditor
            sql={currentSql}
            onSqlChange={setCurrentSql}
            onRun={handleRun}
            onRegenerate={handleRegenerate}
            isRunning={isExecuting}
            isRegenerating={isGenerating}
          />

          {/* Explanation */}
          {currentGenResult?.explanation && (
            <SqlExplanation explanation={currentGenResult.explanation} />
          )}

          {/* Results */}
          <QueryResults
            results={executeResult}
            error={execError || executeError}
            isLoading={isExecuting}
            databaseId={databaseId}
          />
        </>
      )}
    </div>
  );
}
