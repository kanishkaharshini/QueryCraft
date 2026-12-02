// Shared TypeScript types for QueryCraft

export interface DatabaseInfo {
  id: string;
  name: string;
  table_count: number;
  description: string;
}

export interface ColumnInfo {
  name: string;
  type: string;
  primary_key: boolean;
  nullable: boolean;
  foreign_key?: { table: string; column: string } | null;
}

export interface TableInfo {
  name: string;
  row_count: number;
  columns: ColumnInfo[];
}

export interface SchemaResponse {
  database_id: string;
  database_name: string;
  tables: TableInfo[];
}

export interface GenerateQueryRequest {
  database_id: string;
  question: string;
}

export interface GenerateQueryResponse {
  sql: string;
  explanation: string;
  mode: 'ai' | 'fallback';
  warnings: string[];
  clarification_required: boolean;
}

export interface ExecuteQueryRequest {
  database_id: string;
  sql: string;
}

export interface ExecuteQueryResponse {
  columns: string[];
  rows: unknown[][];
  row_count: number;
  execution_time_ms: number;
  success: boolean;
  error: string | null;
}

export interface HealthResponse {
  status: string;
  ai_mode: 'gemini' | 'fallback';
  model: string | null;
  version: string;
}

export interface ExamplesResponse {
  database_id: string;
  examples: string[];
}

export interface QueryHistoryEntry {
  id: string;
  question: string;
  sql: string;
  database_id: string;
  database_name: string;
  timestamp: string;
  mode: 'ai' | 'fallback';
  executed: boolean;
  row_count?: number;
}
