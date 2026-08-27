import { defineStore } from 'pinia'
import { ref } from 'vue'
import { api, type Article } from '../api'

export const useRadarStore = defineStore('radar', () => {
  const articles = ref<Article[]>([])
  const stats = ref<Record<string, number>>({})
  const loading = ref(false)
  const error = ref('')
  async function loadDashboard() {
    loading.value = true; error.value = ''
    try {
      const [articleData, statData] = await Promise.all([api.articles('?page_size=8'), api.stats()])
      articles.value = articleData.items; stats.value = statData
    } catch (cause) { error.value = cause instanceof Error ? cause.message : String(cause) }
    finally { loading.value = false }
  }
  return { articles, stats, loading, error, loadDashboard }
})
