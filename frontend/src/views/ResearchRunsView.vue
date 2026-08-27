<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { api, type ResearchRun } from '../api'
import { buildQuery, formatDate, formatDuration } from '../utils'
import PageHeader from '../components/PageHeader.vue'
import EmptyState from '../components/EmptyState.vue'
import LoadingState from '../components/LoadingState.vue'
import ErrorBanner from '../components/ErrorBanner.vue'
import PaginationBar from '../components/PaginationBar.vue'

const items = ref<ResearchRun[]>([]); const total = ref(0); const page = ref(1); const pageSize = 20
const loading = ref(false); const error = ref(''); const status = ref('all')
const statusLabels: Record<string, string> = { all: '全部', completed: '已完成', failed: '失败', running: '运行中' }
const visibleItems = computed(() => status.value === 'all' ? items.value : items.value.filter(item => item.status === status.value))
async function load() {
  loading.value = true; error.value = ''
  try { const data = await api.runs(buildQuery({ page: page.value, page_size: pageSize })); items.value = data.items; total.value = data.total }
  catch (cause) { error.value = cause instanceof Error ? cause.message : String(cause) }
  finally { loading.value = false }
}
function changePage(value: number) { page.value = value; void load() }
onMounted(load)
</script>
<template><div class="page">
  <PageHeader title="研究运行" subtitle="追踪 Agent 每一轮搜索、筛选、抓取与保存的完整结果。" />
  <div class="run-toolbar"><div><button v-for="value in ['all','completed','failed','running']" :key="value" :class="{active:status===value}" @click="status=value">{{ statusLabels[value] }}</button></div><span>共 {{ total }} 次运行</span></div>
  <ErrorBanner v-if="error" :message="error" @retry="load" /><LoadingState v-else-if="loading" />
  <EmptyState v-else-if="!visibleItems.length" title="没有对应的运行记录" />
  <template v-else><div class="table-wrap"><table><thead><tr><th>运行时间</th><th>耗时</th><th>Queries</th><th>候选</th><th>抓取</th><th>分析</th><th>保存</th><th>重复</th><th>错误</th><th>状态</th></tr></thead><tbody><tr v-for="run in visibleItems" :key="run.id"><td><RouterLink :to="`/research-runs/${run.id}`">{{ formatDate(run.started_at) }}</RouterLink></td><td>{{ formatDuration(run.duration_seconds) }}</td><td>{{ run.queries_generated }}</td><td>{{ run.candidates_found }}</td><td>{{ run.articles_fetched }}</td><td>{{ run.articles_analyzed }}</td><td>{{ run.articles_saved }}</td><td>{{ run.duplicates_skipped }}</td><td><span :class="{'error-count':run.errors.length}">{{ run.errors.length }}</span></td><td><span class="status" :class="run.status">{{ run.status }}</span></td></tr></tbody></table></div><PaginationBar :page="page" :page-size="pageSize" :total="total" @change="changePage" /></template>
</div></template>
