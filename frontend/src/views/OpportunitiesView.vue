<script setup lang="ts">
import { onMounted, reactive, ref } from 'vue'
import { api, type Article } from '../api'
import { buildQuery } from '../utils'
import PageHeader from '../components/PageHeader.vue'
import ScoreBadge from '../components/ScoreBadge.vue'
import EmptyState from '../components/EmptyState.vue'
import LoadingState from '../components/LoadingState.vue'
import ErrorBanner from '../components/ErrorBanner.vue'
import PaginationBar from '../components/PaginationBar.vue'

const items = ref<Article[]>([]); const total = ref(0); const page = ref(1); const pageSize = 12
const loading = ref(false); const error = ref('')
const filters = reactive({ category: '', min_solo_score: '7' })
async function load() {
  loading.value = true; error.value = ''
  try {
    const data = await api.articles(buildQuery({ min_opportunity_score: 7, min_solo_score: filters.min_solo_score, category: filters.category, sort: 'opportunity_desc', page: page.value, page_size: pageSize }))
    items.value = data.items; total.value = data.total
  } catch (cause) { error.value = cause instanceof Error ? cause.message : String(cause) }
  finally { loading.value = false }
}
function search() { page.value = 1; void load() }
function changePage(value: number) { page.value = value; void load() }
onMounted(load)
</script>
<template><div class="page">
  <PageHeader eyebrow="HIGH-CONVICTION SIGNALS" title="创业机会" subtitle="机会评分至少 7 分，并按潜力从高到低排列。" />
  <form class="opportunity-filters" @submit.prevent="search"><label><span>类别</span><input v-model="filters.category" placeholder="全部类别"></label><label><span>最低 Solo 评分</span><select v-model="filters.min_solo_score"><option value="">不限</option><option v-for="n in [5,6,7,8,9]" :key="n" :value="n">{{ n }}+</option></select></label><button class="button">更新结果</button><b>{{ total }} 个机会</b></form>
  <ErrorBanner v-if="error" :message="error" @retry="load" /><LoadingState v-else-if="loading" />
  <EmptyState v-else-if="!items.length" title="还没有高潜机会" text="Agent 会持续筛选。达到机会阈值的文章将在此自动出现。" />
  <template v-else><div class="opportunity-list"><RouterLink v-for="item in items" :key="item.id" :to="`/articles/${item.id}`" class="opportunity"><div class="score-large">{{ item.opportunity_score }}<small>/10</small></div><div><span class="tag">{{ item.category || '机会' }}</span><h2>{{ item.title }}</h2><p>{{ item.analysis_reason }}</p><dl><div><dt>商业模式</dt><dd>{{ item.business_model || '文章未说明' }}</dd></div><div><dt>收入</dt><dd>{{ item.revenue || '文章未说明' }}</dd></div><div><dt>获客</dt><dd>{{ item.customer_acquisition.join(' · ') || '文章未说明' }}</dd></div></dl></div><ScoreBadge :score="item.solo_developer_score" label="SOLO" /></RouterLink></div><PaginationBar :page="page" :page-size="pageSize" :total="total" @change="changePage" /></template>
</div></template>
