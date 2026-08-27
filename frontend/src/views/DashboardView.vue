<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { api } from '../api'
import { useRadarStore } from '../stores/radar'
import PageHeader from '../components/PageHeader.vue'
import ScoreBadge from '../components/ScoreBadge.vue'
import EmptyState from '../components/EmptyState.vue'

const store = useRadarStore(); const agent = ref<Record<string, unknown>>({})
onMounted(async () => { await Promise.all([store.loadDashboard(), api.agent().then(v => agent.value = v)]) })
const date = (value: unknown) => value ? new Date(String(value)).toLocaleString('zh-CN') : '尚无记录'
</script>
<template><div class="page">
  <PageHeader title="情报概览" subtitle="你的本地 AI 研究员正在持续观察创业信号。"><RouterLink class="button ghost" to="/agent"><i :class="String(agent.status)" /> Agent {{ agent.status || '...' }}</RouterLink></PageHeader>
  <section class="status-strip"><div><span>LAST RESEARCH RUN</span><b>{{ date(agent.last_run) }}</b></div><div><span>NEXT RESEARCH RUN</span><b>{{ date(agent.next_run) }}</b></div><div><span>LOCAL MODEL</span><b>{{ agent.current_model || '未连接' }}</b></div></section>
  <section class="metrics">
    <article><small>今日新文章</small><strong>{{ store.stats.today_articles || 0 }}</strong><span>过去 24 小时发现</span></article>
    <article><small>全部文章</small><strong>{{ store.stats.total_articles || 0 }}</strong><span>已验证并保存</span></article>
    <article class="accent"><small>高潜机会</small><strong>{{ store.stats.high_opportunity || 0 }}</strong><span>机会评分 ≥ 7</span></article>
    <article><small>适合独立开发</small><strong>{{ store.stats.solo_friendly || 0 }}</strong><span>Solo 评分 ≥ 7</span></article>
  </section>
  <div class="section-title"><div><p>LATEST SIGNALS</p><h2>最新发现</h2></div><RouterLink to="/articles">查看全部 →</RouterLink></div>
  <EmptyState v-if="!store.loading && !store.articles.length" />
  <div v-else class="finding-grid"><RouterLink v-for="article in store.articles" :key="article.id" :to="`/articles/${article.id}`" class="finding"><div><span class="tag">{{ article.category || '未分类' }}</span><span>{{ article.source }}</span></div><h3>{{ article.title }}</h3><p>{{ article.summary }}</p><footer><ScoreBadge :score="article.opportunity_score" label="机会" /><span>{{ new Date(article.collected_at).toLocaleDateString('zh-CN') }}</span></footer></RouterLink></div>
</div></template>
