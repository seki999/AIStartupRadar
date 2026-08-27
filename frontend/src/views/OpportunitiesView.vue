<script setup lang="ts">
import { onMounted, ref } from 'vue'; import { api, type Article } from '../api'
import PageHeader from '../components/PageHeader.vue'; import ScoreBadge from '../components/ScoreBadge.vue'; import EmptyState from '../components/EmptyState.vue'
const items = ref<Article[]>([]); onMounted(async () => items.value = (await api.articles('?min_opportunity_score=7&sort=opportunity_desc&page_size=50')).items)
</script>
<template><div class="page"><PageHeader eyebrow="HIGH-CONVICTION SIGNALS" title="创业机会" subtitle="按机会评分排序，只展示评分达到 7 分的研究结论。" />
  <EmptyState v-if="!items.length" title="还没有高潜机会" text="Agent 会持续筛选。达到机会阈值的文章将在此自动出现。" />
  <div v-else class="opportunity-list"><RouterLink v-for="item in items" :key="item.id" :to="`/articles/${item.id}`" class="opportunity"><div class="score-large">{{ item.opportunity_score }}<small>/10</small></div><div><span class="tag">{{ item.category || '机会' }}</span><h2>{{ item.title }}</h2><p>{{ item.analysis_reason }}</p><dl><div><dt>商业模式</dt><dd>{{ item.business_model || '文章未说明' }}</dd></div><div><dt>收入</dt><dd>{{ item.revenue || '文章未说明' }}</dd></div><div><dt>获客</dt><dd>{{ item.customer_acquisition.join(' · ') || '文章未说明' }}</dd></div></dl></div><ScoreBadge :score="item.solo_developer_score" label="SOLO" /></RouterLink></div>
</div></template>
