import { describe, it, expect, vi } from 'vitest';
import { render, screen } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { QueryHistory } from '../components/history/QueryHistory';
import type { QueryHistoryEntry } from '../types';

const mockEntry: QueryHistoryEntry = {
  id: '1',
  question: 'Show all students',
  sql: 'SELECT * FROM students LIMIT 100',
  database_id: 'university',
  database_name: 'University Database',
  timestamp: new Date().toISOString(),
  mode: 'fallback',
  executed: true,
  row_count: 30,
};

describe('QueryHistory', () => {
  it('shows empty state when no entries', () => {
    render(<QueryHistory entries={[]} onReuse={vi.fn()} onClear={vi.fn()} />);
    expect(screen.getByTestId('history-empty')).toBeTruthy();
  });

  it('shows history entries', () => {
    render(<QueryHistory entries={[mockEntry]} onReuse={vi.fn()} onClear={vi.fn()} />);
    expect(screen.getByTestId('query-history')).toBeTruthy();
    expect(screen.getAllByTestId('history-entry').length).toBe(1);
  });

  it('shows the question text', () => {
    render(<QueryHistory entries={[mockEntry]} onReuse={vi.fn()} onClear={vi.fn()} />);
    expect(screen.getByText('Show all students')).toBeTruthy();
  });

  it('calls onClear when clear button is clicked', async () => {
    const onClear = vi.fn();
    render(<QueryHistory entries={[mockEntry]} onReuse={vi.fn()} onClear={onClear} />);
    await userEvent.click(screen.getByTestId('clear-history-button'));
    expect(onClear).toHaveBeenCalled();
  });

  it('calls onReuse when reuse button is clicked', async () => {
    const onReuse = vi.fn();
    render(<QueryHistory entries={[mockEntry]} onReuse={onReuse} onClear={vi.fn()} />);
    const reuseButtons = screen.getAllByText(/Reuse Question/i);
    await userEvent.click(reuseButtons[0]);
    expect(onReuse).toHaveBeenCalledWith(mockEntry);
  });

  it('shows multiple entries', () => {
    const entries = [
      mockEntry,
      { ...mockEntry, id: '2', question: 'Find students older than 20' },
    ];
    render(<QueryHistory entries={entries} onReuse={vi.fn()} onClear={vi.fn()} />);
    expect(screen.getAllByTestId('history-entry').length).toBe(2);
  });
});
