import { useState, useRef } from 'react';
import { Sparkles, Loader2 } from 'lucide-react';

interface QueryInputProps {
  onGenerate: (question: string) => void;
  isLoading: boolean;
  disabled?: boolean;
  initialValue?: string;
}

export function QueryInput({ onGenerate, isLoading, disabled, initialValue }: QueryInputProps) {
  const [question, setQuestion] = useState(initialValue || '');
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const handleSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = question.trim();
    if (trimmed && !isLoading) {
      onGenerate(trimmed);
    }
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && (e.ctrlKey || e.metaKey)) {
      handleSubmit(e as unknown as React.FormEvent);
    }
  };

  // Allow parent to set initial value from history reuse
  if (initialValue !== undefined && initialValue !== question && !textareaRef.current?.matches(':focus')) {
    setQuestion(initialValue);
  }

  return (
    <form onSubmit={handleSubmit} className="flex flex-col gap-3">
      <div className="relative">
        <textarea
          ref={textareaRef}
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Ask something about your database... (Ctrl+Enter to generate)"
          rows={3}
          disabled={isLoading || disabled}
          className="w-full resize-none rounded-xl bg-qc-card border border-qc-border text-qc-text
            placeholder:text-qc-muted text-sm px-4 py-3 pr-4
            focus:outline-none focus:border-qc-orange/60 focus:shadow-orange-glow-sm
            disabled:opacity-50 disabled:cursor-not-allowed transition-all"
          aria-label="Natural language question"
          data-testid="query-input"
        />
      </div>

      <button
        type="submit"
        disabled={isLoading || disabled || !question.trim()}
        className="flex items-center justify-center gap-2 px-6 py-2.5 rounded-lg
          bg-qc-orange text-white font-medium text-sm
          hover:bg-qc-orange/90 shadow-orange-glow-sm
          disabled:opacity-50 disabled:cursor-not-allowed disabled:shadow-none
          transition-all duration-200 self-start"
        data-testid="generate-button"
      >
        {isLoading ? (
          <>
            <Loader2 size={15} className="animate-spin" />
            Generating...
          </>
        ) : (
          <>
            <Sparkles size={15} />
            Generate SQL
          </>
        )}
      </button>
    </form>
  );
}
