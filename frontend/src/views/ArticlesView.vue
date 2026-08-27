<script setup lang="ts">
import { onMounted, ref } from 'vue'
import { api, type Article } from '../api'
import PageHeader from '../components/PageHeader.vue'; import ScoreBadge from '../components/ScoreBadge.vue'; import EmptyState from '../components/EmptyState.vue'
const items = ref<Article[]>([]); const keyword = ref(''); const total = ref(0); const loading = ref(false)
async function load() { loading.value = true; const data = await api.articles(`?keyword=${encodeURIComponent(keyword.value)}&page_size=50`); items.value = data.items; total.value = data.total; loading.value = false }
onMounted(load)
</script>
<template><div class="page"><PageHeader title="研究文章" subtitle="Agent 自动发现、提取并完成事实约束分析的内容。" />
  <form class="toolbar" @submit.prevent="load"><input v-model="keyword" placeholder="搜索标题、摘要或公司…"><button class="button">搜索</button><span>{{ total }} 篇文章</span></form>
  <EmptyState v-if="!loading && !items.length" />
  <div v-else class="table-wrap"><table><thead><tr><th>标题</th><th>来源</th><th>类别</th><th>公司</th><th>收入</th><th>Solo</th><th>机会</th><th>收集时间</th></tr></thead><tbody><tr v-for="item in items" :key="item.id"><td><RouterLink :to="`/articles/${item.id}`">{{ item.title }}</RouterLink></td><td>{{ item.source }}</td><td><span class="tag">{{ item.category || '—' }}</span></td><td>{{ item.company_name || '—' }}</td><td>{{ item.revenue || '—' }}</td><td><ScoreBadge :score="item.solo_developer_score" /></td><td><ScoreBadge :score="item.opportunity_score" /></td><td>{{ new Date(item.collected_at).toLocaleDateString('zh-CN') }}</td></tr></tbody></table></div>
</div></template>
