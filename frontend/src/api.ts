export interface Article {
  id: number; title: string; url: string; final_url: string | null; source: string; author: string | null
  category: string | null; company_name: string | null; founder_name: string | null; product_name: string | null
  summary: string; content: string; business_model: string | null; target_customer: string | null
  pricing: string | null; revenue: string | null; technology: string[]; customer_acquisition: string[]
  key_insights: string[]; solo_founder: boolean | null; solo_developer_score: number
  opportunity_score: number; confidence_score: number; analysis_reason: string
  discovery_query: string | null; collected_at: string; published_at: string | null; created_at: string
}
export interface ResearchRun { id: number; started_at: string; finished_at: string | null; status: string; queries_generated: number; candidates_found: number; articles_fetched: number; articles_analyzed: number; articles_saved: number; duplicates_skipped: number; errors: string[]; duration_seconds: number | null }

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`/api${path}`, options)
  if (!response.ok) throw new Error((await response.text()) || `HTTP ${response.status}`)
  return response.json() as Promise<T>
}

export const api = {
  articles: (query = '') => request<{items: Article[]; total: number}>(`/articles${query}`),
  article: (id: string) => request<Article>(`/articles/${id}`),
  stats: () => request<Record<string, number>>('/stats'),
  agent: () => request<Record<string, unknown>>('/agent/status'),
  runAgent: () => request('/agent/run', { method: 'POST' }),
  runs: () => request<{items: ResearchRun[]; total: number}>('/research-runs'),
  run: (id: string) => request<ResearchRun & {queries: Record<string, unknown>[]; sources: Record<string, unknown>[]; articles: Record<string, unknown>[]}>(`/research-runs/${id}`),
  settings: () => request<Record<string, unknown>>('/settings'),
}
