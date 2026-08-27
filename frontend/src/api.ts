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
export interface Paginated<T> { items: T[]; total: number; page: number; page_size: number }
export interface Stats {
  total_articles: number; today_articles: number; high_opportunity: number; solo_friendly: number
  categories: Record<string, number>
}
export interface AgentStatus {
  status: 'running' | 'idle' | 'error' | 'disabled'; enabled: boolean; last_run: string | null
  next_run: string | null; current_model: string | null; llm_connected: boolean
  articles_found: number; articles_saved: number; errors: string[]
}
export interface SettingsData {
  database: string; lm_studio_url: string; current_model: string | null; agent_interval_hours: number
  search_provider: string; rss_feeds: {name: string; url: string}[]; max_articles_per_run: number
}
export interface ResearchRunDetail extends ResearchRun {
  queries: {query: string; language: string; provider: string; results_count: number}[]
  sources: {source: string; results_count: number}[]
  articles: {id: number; title: string; source: string; opportunity_score: number}[]
}

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`/api${path}`, options)
  if (!response.ok) {
    const text = await response.text()
    try { throw new Error(JSON.parse(text).detail || `HTTP ${response.status}`) }
    catch (cause) { if (cause instanceof SyntaxError) throw new Error(text || `HTTP ${response.status}`); throw cause }
  }
  return response.json() as Promise<T>
}

export const api = {
  articles: (query = '') => request<Paginated<Article>>(`/articles${query}`),
  article: (id: string) => request<Article>(`/articles/${id}`),
  stats: () => request<Stats>('/stats'),
  agent: () => request<AgentStatus>('/agent/status'),
  runAgent: () => request('/agent/run', { method: 'POST' }),
  runs: (query = '') => request<Paginated<ResearchRun>>(`/research-runs${query}`),
  run: (id: string) => request<ResearchRunDetail>(`/research-runs/${id}`),
  settings: () => request<SettingsData>('/settings'),
}
