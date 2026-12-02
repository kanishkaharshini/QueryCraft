import { describe, it, expect, vi, beforeEach } from 'vitest';
import { render, screen, waitFor } from '@testing-library/react';
import userEvent from '@testing-library/user-event';
import { QueryClient, QueryClientProvider } from '@tanstack/react-query';
import { BrowserRouter } from 'react-router-dom';
import { Dashboard } from '../pages/Dashboard';
import * as api from '../services/api';

vi.mock('../services/api');

const mockedApi = vi.mocked(api);

function renderWithProviders(ui: React.ReactElement) {
  const client = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  return render(
    <QueryClientProvider client={client}>
      <BrowserRouter>{ui}</BrowserRouter>
    </QueryClientProvider>
  );
}

beforeEach(() => {
  vi.clearAllMocks();

  mockedApi.getDatabases.mockResolvedValue([
    { id: 'university', name: 'University Database', table_count: 5, description: '' },
    { id: 'company', name: 'Company Database', table_count: 4, description: '' },
  ]);

  mockedApi.getExamples.mockResolvedValue({
    database_id: 'university',
    examples: ['Show all students.', 'Find students older than 20.'],
  });

  mockedApi.generateQuery.mockResolvedValue({
    sql: 'SELECT * FROM students LIMIT 100',
    explanation: 'SELECT: Retrieves all columns.\n\nFROM: Reads from students table.',
    mode: 'fallback',
    warnings: ['Demo Mode'],
    clarification_required: false,
  });

  mockedApi.executeQuery.mockResolvedValue({
    columns: ['id', 'name', 'age'],
    rows: [[1, 'Alice', 20], [2, 'Bob', 22]],
    row_count: 2,
    execution_time_ms: 4.2,
    success: true,
    error: null,
  });
});

describe('Dashboard', () => {
  it('renders the welcome heading', () => {
    renderWithProviders(<Dashboard />);
    expect(screen.getByText(/What would you like to know/)).toBeTruthy();
  });

  it('renders the generate button', () => {
    renderWithProviders(<Dashboard />);
    expect(screen.getByTestId('generate-button')).toBeTruthy();
  });

  it('renders the query input', () => {
    renderWithProviders(<Dashboard />);
    expect(screen.getByTestId('query-input')).toBeTruthy();
  });

  it('shows the database selector', async () => {
    renderWithProviders(<Dashboard />);
    await waitFor(() => {
      expect(screen.getByTestId('database-selector')).toBeTruthy();
    });
  });

  it('shows example questions after load', async () => {
    renderWithProviders(<Dashboard />);
    await waitFor(() => {
      expect(screen.getByTestId('example-questions')).toBeTruthy();
    });
  });

  it('calls generateQuery when example is clicked', async () => {
    renderWithProviders(<Dashboard />);
    await waitFor(() => {
      expect(screen.queryAllByTestId('example-question').length).toBeGreaterThan(0);
    });
    const examples = screen.queryAllByTestId('example-question');
    await userEvent.click(examples[0]);
    await waitFor(() => {
      expect(mockedApi.generateQuery).toHaveBeenCalled();
    });
  });

  it('calls generateQuery when form is submitted', async () => {
    renderWithProviders(<Dashboard />);
    // Type a question using userEvent (more reliable for controlled inputs)
    const input = screen.getByTestId('query-input') as HTMLTextAreaElement;
    await userEvent.click(input);
    await userEvent.keyboard('Show all students');
    // Verify the generate button became enabled and click it  
    await waitFor(() => {
      const btn = screen.getByTestId('generate-button');
      expect(btn).not.toBeDisabled();
    });
    await userEvent.click(screen.getByTestId('generate-button'));
    await waitFor(() => {
      expect(mockedApi.generateQuery).toHaveBeenCalled();
    });
  });

  it('displays the SQL editor after generation', async () => {
    renderWithProviders(<Dashboard />);
    const input = screen.getByTestId('query-input');
    await userEvent.type(input, 'Show all students');
    await userEvent.click(screen.getByTestId('generate-button'));
    await waitFor(() => {
      expect(screen.getByTestId('sql-editor')).toBeTruthy();
    });
  });

  it('displays the mode indicator after generation', async () => {
    renderWithProviders(<Dashboard />);
    const input = screen.getByTestId('query-input');
    await userEvent.type(input, 'Show all');
    await userEvent.click(screen.getByTestId('generate-button'));
    await waitFor(() => {
      expect(screen.getByTestId('mode-indicator')).toBeTruthy();
    });
  });

  it('calls executeQuery when Run Query is clicked', async () => {
    renderWithProviders(<Dashboard />);
    const input = screen.getByTestId('query-input');
    await userEvent.type(input, 'Show all students');
    await userEvent.click(screen.getByTestId('generate-button'));
    await waitFor(() => screen.getByTestId('run-query-button'));
    await userEvent.click(screen.getByTestId('run-query-button'));
    await waitFor(() => {
      expect(mockedApi.executeQuery).toHaveBeenCalled();
    });
  });

  it('displays results table after execution', async () => {
    renderWithProviders(<Dashboard />);
    const input = screen.getByTestId('query-input');
    await userEvent.type(input, 'Show all students');
    await userEvent.click(screen.getByTestId('generate-button'));
    await waitFor(() => screen.getByTestId('run-query-button'));
    await userEvent.click(screen.getByTestId('run-query-button'));
    await waitFor(() => {
      expect(screen.getByTestId('results-table')).toBeTruthy();
    });
  });

  it('handles generation errors gracefully', async () => {
    mockedApi.generateQuery.mockRejectedValueOnce(new Error('AI service unavailable'));
    renderWithProviders(<Dashboard />);
    const input = screen.getByTestId('query-input');
    await userEvent.type(input, 'Show all students');
    await userEvent.click(screen.getByTestId('generate-button'));
    // The mutation resolves (rejected), so loading state clears
    await waitFor(() => {
      // SQL editor should NOT appear after a failed generation
      expect(screen.queryByTestId('sql-editor')).toBeNull();
    }, { timeout: 3000 });
  });

  it('database selector changes the active database', async () => {
    renderWithProviders(<Dashboard />);
    // Wait for database list to load
    await waitFor(() => {
      expect(screen.getByTestId('database-selector')).toBeTruthy();
    });
    await waitFor(() => {
      const selector = screen.getByTestId('database-selector') as HTMLSelectElement;
      expect(selector.options.length).toBeGreaterThan(1);
    });
    const selector = screen.getByTestId('database-selector') as HTMLSelectElement;
    await userEvent.selectOptions(selector, 'company');
    expect(selector.value).toBe('company');
  });

  it('copy SQL button is present in editor', async () => {
    renderWithProviders(<Dashboard />);
    const input = screen.getByTestId('query-input');
    await userEvent.type(input, 'Show all students');
    await userEvent.click(screen.getByTestId('generate-button'));
    await waitFor(() => {
      expect(screen.getByTestId('copy-sql-button')).toBeTruthy();
    });
  });

  it('shows empty state when query returns no rows', async () => {
    mockedApi.executeQuery.mockResolvedValueOnce({
      columns: ['id'],
      rows: [],
      row_count: 0,
      execution_time_ms: 1,
      success: true,
      error: null,
    });
    renderWithProviders(<Dashboard />);
    const input = screen.getByTestId('query-input');
    await userEvent.type(input, 'Show all students');
    await userEvent.click(screen.getByTestId('generate-button'));
    await waitFor(() => screen.getByTestId('run-query-button'));
    await userEvent.click(screen.getByTestId('run-query-button'));
    await waitFor(() => {
      expect(screen.getByTestId('results-empty')).toBeTruthy();
    });
  });
});
