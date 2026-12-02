import { useMutation } from '@tanstack/react-query';
import { generateQuery, getErrorMessage } from '../services/api';
import type { GenerateQueryRequest, GenerateQueryResponse } from '../types';

interface UseQueryGeneratorResult {
  generate: (request: GenerateQueryRequest) => void;
  data: GenerateQueryResponse | undefined;
  isLoading: boolean;
  error: string | null;
  reset: () => void;
}

export function useQueryGenerator(
  onSuccess?: (data: GenerateQueryResponse) => void
): UseQueryGeneratorResult {
  const mutation = useMutation({
    mutationFn: generateQuery,
    onSuccess,
  });

  return {
    generate: mutation.mutate,
    data: mutation.data,
    isLoading: mutation.isPending,
    error: mutation.error ? getErrorMessage(mutation.error) : null,
    reset: mutation.reset,
  };
}
