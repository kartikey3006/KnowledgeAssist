const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

export interface DocumentInfo {
  doc_id: string;
  filename: string;
  status: "processing" | "ready" | "failed";
  num_chunks: number;
  num_pages: number;
  num_tables: number;
  created_at: string;
}

export interface ReasoningStep {
  step: string;
  detail: string;
  duration_ms: number;
}

export interface SourceChunk {
  text: string;
  page: number;
  chunk_type: string;
  relevance_score: number;
  doc_id: string;
  filename: string;
}

export interface QueryResponse {
  query_id: string;
  original_query: string;
  rephrased_query: string | null;
  answer: string;
  confidence: number;
  sources: SourceChunk[];
  reasoning_steps: ReasoningStep[];
  from_cache: boolean;
}

export interface CacheEntry {
  query_id: string;
  query: string;
  answer: string;
  confidence: number;
  hit_count: number;
  created_at: string;
  feedback_score: number | null;
}

export interface Stats {
  total_queries: number;
  avg_confidence: number;
  avg_feedback: number;
  cache_hits: number;
  tracked_terms: number;
  feedback_entries: number;
  popular_terms: [string, number][];
  total_chunks: number;
  total_documents: number;
  llm_configured: boolean;
}

export async function uploadPDF(file: File): Promise<DocumentInfo> {
  const formData = new FormData();
  formData.append("file", file);
  const res = await fetch(`${API_URL}/api/upload`, {
    method: "POST",
    body: formData,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Upload failed" }));
    throw new Error(err.detail || "Upload failed");
  }
  return res.json();
}

export async function queryAgent(
  query: string,
  topK: number = 5,
  docId?: string
): Promise<QueryResponse> {
  const body: Record<string, unknown> = { query, top_k: topK };
  if (docId) body.doc_id = docId;
  const res = await fetch(`${API_URL}/api/query`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: "Query failed" }));
    throw new Error(err.detail || "Query failed");
  }
  return res.json();
}

export async function getDocuments(): Promise<DocumentInfo[]> {
  const res = await fetch(`${API_URL}/api/documents`);
  return res.json();
}

export async function deleteDocument(docId: string): Promise<void> {
  await fetch(`${API_URL}/api/documents/${docId}`, { method: "DELETE" });
}

export async function getCache(): Promise<{
  entries: CacheEntry[];
  stats: { total_queries: number; avg_confidence: number; cache_hits: number };
}> {
  const res = await fetch(`${API_URL}/api/cache`);
  return res.json();
}

export async function submitFeedback(
  queryId: string,
  score: number
): Promise<void> {
  await fetch(`${API_URL}/api/feedback`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ query_id: queryId, score }),
  });
}

export async function getStats(): Promise<Stats> {
  const res = await fetch(`${API_URL}/api/stats`);
  return res.json();
}
