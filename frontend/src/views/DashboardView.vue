<script setup lang="ts">
import { computed, onMounted, onUnmounted, ref } from 'vue'
import { api, type AgentStatus, type Article } from '../api'
import { useRadarStore } from '../stores/radar'
import { formatDate } from '../utils'
import PageHeader from '../components/PageHeader.vue'
import ScoreBadge from '../components/ScoreBadge.vue'
import EmptyState from '../components/EmptyState.vue'
import LoadingState from '../components/LoadingState.vue'
import ErrorBanner from '../components/ErrorBanner.vue'

const store = useRadarStore()
const agent = ref<AgentStatus | null>(null); const top = ref<Article[]>([]); const error = ref('')
const categories = computed(() => Object.entries(store.stats.categories || {}).filter(([name]) => name && name !== 'null').sort((a, b) => b[1] - a[1]).slice(0, 6))
const categoryMax = computed(() => Math.max(1, ...categories.value.map(([, count]) => count)))
let timer: ReturnType<typeof globalThis.setInterval> | undefined
async function load() {
  error.value = ''
  try {
    await Promise.all([
      store.loadDashboard(), api.agent().then(value => agent.value = value),
      api.articles('?min_opportunity_score=7&sort=opportunity_desc&page_size=4').then(value => top.value = value.items),
    ])
  } catch (cause) { error.value = cause instanceof Error ? cause.message : String(cause) }
}
onMounted(async () => { await load(); timer = globalThis.setInterval(() => void api.agent().then(value => agent.value = value), 30_000) })
onUnmounted(() => { if (timer) globalThis.clearInterval(timer) })
</script>

<template><div class="page">
  <PageHeader title="情报概览" subtitle="你的本地 AI 研究员正在持续观察创业信号。"><RouterLink class="button ghost" to="/agent"><i :class="agent?.status" /> Agent {{ agent?.status || '...' }}</RouterLink></PageHeader>
  <ErrorBanner v-if="error || store.error" :message="error || store.error" @retry="load" />
  <section class="status-strip"><div><span>LAST RESEARCH RUN</span><b>{{ formatDate(agent?.last_run) }}</b></div><div><span>NEXT RESEARCH RUN</span><b>{{ formatDate(agent?.next_run) }}</b></div><div><span>LOCAL MODEL</span><b>{{ agent?.current_model || '未连接' }}</b></div></section>
  <section class="metrics">
    <article><small>今日新文章</small><strong>{{ store.stats.today_articles }}</strong><span>今天发现</span></article>
    <article><small>全部文章</small><strong>{{ store.stats.total_articles }}</strong><span>已验证并保存</span></article>
    <article class="accent"><small>高潜机会</small><strong>{{ store.stats.high_opportunity }}</strong><span>机会评分 ≥ 7</span></article>
    <article><small>适合独立开发</small><strong>{{ store.stats.solo_friendly }}</strong><span>Solo 评分 ≥ 7</span></article>
  </section>
  <LoadingState v-if="store.loading" />
  <template v-else>
    <div class="dashboard-columns">
      <section><div class="section-title"><div><p>LATEST SIGNALS</p><h2>最新发现</h2></div><RouterLink to="/articles">查看全部 →</RouterLink></div>
        <EmptyState v-if="!store.articles.length" />
        <div v-else class="finding-grid compact"><RouterLink v-for="article in store.articles.slice(0, 4)" :key="article.id" :to="`/articles/${article.id}`" class="finding"><div><span class="tag">{{ article.category || '未分类' }}</span><span>{{ article.source }}</span></div><h3>{{ article.title }}</h3><p>{{ article.summary }}</p><footer><ScoreBadge :score="article.opportunity_score" label="机会" /><span>{{ new Date(article.collected_at).toLocaleDateString('zh-CN') }}</span></footer></RouterLink></div>
      </section>
      <aside><div class="section-title"><div><p>CATEGORY MIX</p><h2>研究分布</h2></div></div>
        <div class="category-chart panel"><div v-for="([name, count]) in categories" :key="name" class="category-row"><div><span>{{ name }}</span><b>{{ count }}</b></div><i><em :style="{width: `${count / categoryMax * 100}%`}" /></i></div><p v-if="!categories.length">保存文章后显示类别分布。</p></div>
      </aside>
    </div>
    <div class="section-title"><div><p>TOP OPPORTUNITIES</p><h2>最高潜力机会</h2></div><RouterLink to="/opportunities">查看机会 →</RouterLink></div>
    <EmptyState v-if="!top.length" title="暂无高潜机会" text="机会评分达到 7 分后会出现在这里。" />
    <div v-else class="top-strip"><RouterLink v-for="article in top" :key="article.id" :to="`/articles/${article.id}`"><ScoreBadge :score="article.opportunity_score" /><div><b>{{ article.title }}</b><span>{{ article.business_model || '商业模式未说明' }}</span></div></RouterLink></div>
  </template>
</div></template>
