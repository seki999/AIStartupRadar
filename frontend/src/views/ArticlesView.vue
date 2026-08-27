<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { api, type Article } from '../api'
import { buildQuery } from '../utils'
import PageHeader from '../components/PageHeader.vue'
import ScoreBadge from '../components/ScoreBadge.vue'
import EmptyState from '../components/EmptyState.vue'
import LoadingState from '../components/LoadingState.vue'
import ErrorBanner from '../components/ErrorBanner.vue'
import PaginationBar from '../components/PaginationBar.vue'

const route = useRoute(); const router = useRouter()
const items = ref<Article[]>([]); const total = ref(0); const loading = ref(false); const error = ref('')
const page = ref(Number(route.query.page) || 1); const pageSize = ref(Number(route.query.page_size) || 20)
const filters = reactive({
  keyword: String(route.query.keyword || ''), category: String(route.query.category || ''),
  source: String(route.query.source || ''), min_solo_score: String(route.query.min_solo_score || ''),
  min_opportunity_score: String(route.query.min_opportunity_score || ''), date_from: String(route.query.date_from || ''),
  date_to: String(route.query.date_to || ''), sort: String(route.query.sort || 'collected_at_desc'),
})

function query() {
  return buildQuery({ ...filters, date_from: filters.date_from ? `${filters.date_from}T00:00:00Z` : '', date_to: filters.date_to ? `${filters.date_to}T23:59:59Z` : '', page: page.value, page_size: pageSize.value })
}
async function load() {
  loading.value = true; error.value = ''
  try {
    const value = query(); await router.replace({ query: Object.fromEntries(new globalThis.URLSearchParams(value.slice(1))) })
    const data = await api.articles(value); items.value = data.items; total.value = data.total
  } catch (cause) { error.value = cause instanceof Error ? cause.message : String(cause) }
  finally { loading.value = false }
}
function search() { page.value = 1; void load() }
function reset() { Object.assign(filters, { keyword: '', category: '', source: '', min_solo_score: '', min_opportunity_score: '', date_from: '', date_to: '', sort: 'collected_at_desc' }); page.value = 1; void load() }
function changePage(value: number) { page.value = value; void load() }
onMounted(load)
</script>

<template><div class="page">
  <PageHeader title="研究文章" subtitle="搜索并组合筛选 Agent 已完成事实约束分析的内容。" />
  <form class="filter-panel" @submit.prevent="search">
    <label class="wide"><span>关键词</span><input v-model="filters.keyword" placeholder="标题、摘要或公司"></label>
    <label><span>类别</span><input v-model="filters.category" placeholder="例如 AI SaaS"></label>
    <label><span>来源</span><input v-model="filters.source" placeholder="例如 Hacker News"></label>
    <label><span>最低 Solo 评分</span><select v-model="filters.min_solo_score"><option value="">不限</option><option v-for="n in [5,6,7,8,9]" :key="n" :value="n">{{ n }}+</option></select></label>
    <label><span>最低机会评分</span><select v-model="filters.min_opportunity_score"><option value="">不限</option><option v-for="n in [5,6,7,8,9]" :key="n" :value="n">{{ n }}+</option></select></label>
    <label><span>开始日期</span><input v-model="filters.date_from" type="date"></label>
    <label><span>结束日期</span><input v-model="filters.date_to" type="date"></label>
    <label><span>排序</span><select v-model="filters.sort"><option value="collected_at_desc">最近收集</option><option value="opportunity_desc">机会评分</option><option value="solo_desc">Solo 评分</option><option value="title_asc">标题 A–Z</option></select></label>
    <div class="filter-actions"><button class="button" type="submit">应用筛选</button><button class="text-button" type="button" @click="reset">清除</button></div>
  </form>
  <div class="result-bar"><span><b>{{ total }}</b> 篇文章</span><label>每页 <select v-model.number="pageSize" @change="search"><option :value="10">10</option><option :value="20">20</option><option :value="50">50</option></select></label></div>
  <ErrorBanner v-if="error" :message="error" @retry="load" />
  <LoadingState v-else-if="loading" />
  <EmptyState v-else-if="!items.length" title="没有符合条件的文章" text="调整筛选条件，或等待 Agent 完成下一轮研究。" />
  <template v-else>
    <div class="table-wrap"><table><thead><tr><th>标题</th><th>来源</th><th>类别</th><th>公司</th><th>收入</th><th>Solo</th><th>机会</th><th>收集时间</th></tr></thead><tbody><tr v-for="item in items" :key="item.id"><td><RouterLink :to="`/articles/${item.id}`">{{ item.title }}</RouterLink><small>{{ item.summary }}</small></td><td>{{ item.source }}</td><td><span class="tag">{{ item.category || '—' }}</span></td><td>{{ item.company_name || '—' }}</td><td>{{ item.revenue || '—' }}</td><td><ScoreBadge :score="item.solo_developer_score" /></td><td><ScoreBadge :score="item.opportunity_score" /></td><td>{{ new Date(item.collected_at).toLocaleDateString('zh-CN') }}</td></tr></tbody></table></div>
    <PaginationBar :page="page" :page-size="pageSize" :total="total" @change="changePage" />
  </template>
</div></template>
