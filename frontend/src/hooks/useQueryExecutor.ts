import { useMutation } from '@tanstack/react-query';
import { executeQuery, getErrorMessage } from '../services/api';
import type { ExecuteQueryRequest, ExecuteQueryResponse } from '../types';

interface UseQueryExecutorResult {
  execute: (request: ExecuteQueryRequest) => void;
  data: ExecuteQueryResponse | undefined;
  isLoading: boolean;
  error: string | null;
  reset: () => void;
}

export function useQueryExecutor(
  onSuccess?: (data: ExecuteQueryResponse) => void
): UseQueryExecutorResult {
  const mutation = useMutation({
    mutationFn: executeQuery,
    onSuccess,
  });

  return {
    execute: mutation.mutate,
    data: mutation.data,
    isLoading: mutation.isPending,
    error: mutation.error ? getErrorMessage(mutation.error) : null,
    reset: mutation.reset,
  };
}
