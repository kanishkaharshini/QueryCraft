/// <reference types="vite/client" />

import axios from 'axios';
import type {
  DatabaseInfo,
  ExecuteQueryRequest,
  ExecuteQueryResponse,
  ExamplesResponse,
  GenerateQueryRequest,
  GenerateQueryResponse,
  HealthResponse,
  SchemaResponse,
} from '../types';

const BASE_URL = import.meta.env.VITE_API_BASE_URL || 'http://localhost:8000/api';

export const apiClient = axios.create({
  baseURL: BASE_URL,
  timeout: 30000,
  headers: { 'Content-Type': 'application/json' },
});

// ─── API Functions ────────────────────────────────────────────────────────────

export async function getHealth(): Promise<HealthResponse> {
  const { data } = await apiClient.get<HealthResponse>('/health');
  return data;
}

export async function getDatabases(): Promise<DatabaseInfo[]> {
  const { data } = await apiClient.get<DatabaseInfo[]>('/databases');
  return data;
}

export async function getSchema(databaseId: string): Promise<SchemaResponse> {
  const { data } = await apiClient.get<SchemaResponse>(`/databases/${databaseId}/schema`);
  return data;
}

export async function generateQuery(request: GenerateQueryRequest): Promise<GenerateQueryResponse> {
  const { data } = await apiClient.post<GenerateQueryResponse>('/query/generate', request);
  return data;
}

export async function executeQuery(request: ExecuteQueryRequest): Promise<ExecuteQueryResponse> {
  const { data } = await apiClient.post<ExecuteQueryResponse>('/query/execute', request);
  return data;
}

export async function getExamples(databaseId: string): Promise<ExamplesResponse> {
  const { data } = await apiClient.get<ExamplesResponse>(`/query/examples/${databaseId}`);
  return data;
}

// Error helper: extracts a user-friendly message from axios errors
export function getErrorMessage(error: unknown): string {
  if (axios.isAxiosError(error)) {
    const detail = error.response?.data?.detail;
    if (typeof detail === 'string') return detail;
    if (error.response?.status === 408) return 'Query timed out. Try a simpler query.';
    if (error.response?.status === 422) return detail || 'Invalid SQL query.';
    if (error.response?.status === 503) return 'Backend service is unavailable.';
    if (error.code === 'ECONNREFUSED' || error.code === 'ERR_NETWORK') {
      return 'Cannot connect to the backend. Make sure it is running on port 8000.';
    }
  }
  return 'An unexpected error occurred. Please try again.';
}
