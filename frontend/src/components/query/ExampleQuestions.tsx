import { useQuery } from '@tanstack/react-query';
import { getExamples } from '../../services/api';
import { Lightbulb } from 'lucide-react';

interface ExampleQuestionsProps {
  databaseId: string;
  onSelect: (question: string) => void;
  disabled?: boolean;
}

export function ExampleQuestions({ databaseId, onSelect, disabled }: ExampleQuestionsProps) {
  const { data, isLoading } = useQuery({
    queryKey: ['examples', databaseId],
    queryFn: () => getExamples(databaseId),
    staleTime: Infinity,
  });

  if (isLoading) {
    return (
      <div className="flex gap-2 flex-wrap">
        {Array.from({ length: 4 }).map((_, i) => (
          <div key={i} className="h-7 w-32 bg-qc-elevated rounded-full animate-pulse" />
        ))}
      </div>
    );
  }

  if (!data?.examples?.length) return null;

  return (
    <div className="flex flex-col gap-2">
      <div className="flex items-center gap-2 text-xs text-qc-muted">
        <Lightbulb size={12} />
        <span>Try an example</span>
      </div>
      <div className="flex gap-2 flex-wrap" data-testid="example-questions">
        {data.examples.map((example) => (
          <button
            key={example}
            onClick={() => !disabled && onSelect(example)}
            disabled={disabled}
            className="px-3 py-1.5 text-xs rounded-full bg-qc-elevated border border-qc-border
              text-qc-muted hover:text-qc-text hover:border-qc-orange/40
              disabled:opacity-50 disabled:cursor-not-allowed transition-colors"
            data-testid="example-question"
          >
            {example}
          </button>
        ))}
      </div>
    </div>
  );
}
